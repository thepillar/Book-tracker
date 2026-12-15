from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Avg, Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import BookForm
from .models import Book


def home(request):
    """Show the home page of the Book Tracker."""
    book_count = 0
    if request.user.is_authenticated:
        book_count = request.user.books.count()  # only this user's books
    return render(request, 'books/home.html', {'book_count': book_count})


def signup(request):
    """Create a new user account, then log the user in."""
    if request.user.is_authenticated:
        return redirect('book_list')
    if request.method == 'POST':
        # UserCreationForm is built into Django: username + password twice,
        # with password strength checks.
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # log in straight away, no need to type the password again
            messages.success(request, f'Welcome, {user.username}! Your account was created.')
            return redirect('book_list')
    else:
        form = UserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})


# @login_required: if nobody is logged in, send them to the login page first.
# Every view below only ever looks at request.user's own books.

@login_required
def book_list(request):
    """Show the user's books, optionally filtered by status and/or a search word.

    The choices come from the URL's query string (GET parameters), e.g.
    /books/?status=reading&q=achebe
    """
    books = Book.objects.filter(owner=request.user)  # newest first (see Meta.ordering)

    # request.GET works like a dictionary. .get() returns '' if the key is missing.
    status = request.GET.get('status', '')
    query = request.GET.get('q', '').strip()

    # Only filter by a status that really exists in our choices
    if status in Book.Status.values:
        books = books.filter(status=status)
    else:
        status = ''

    if query:
        # Q objects let us say OR: title contains the word OR author contains it.
        # icontains = "contains", ignoring upper/lower case.
        books = books.filter(Q(title__icontains=query) | Q(author__icontains=query))

    context = {
        'books': books,
        'status': status,
        'query': query,
        'status_choices': Book.Status.choices,  # [('want', 'Want to read'), ...]
    }
    return render(request, 'books/book_list.html', context)


@login_required
def stats(request):
    """Numbers about the user's books, calculated by the database."""
    books = Book.objects.filter(owner=request.user)
    total = books.count()

    # aggregate() turns many rows into ONE result, e.g. {'avg_rating': 4.2}.
    # Avg skips books with no rating (NULL).
    averages = books.aggregate(avg_rating=Avg('rating'))

    # values('status') + annotate(Count) = "GROUP BY status": one row per status
    # with how many books have it, e.g. [{'status': 'reading', 'count': 2}, ...]
    counts = {row['status']: row['count'] for row in books.values('status').annotate(count=Count('id'))}
    by_status = []
    for value, label in Book.Status.choices:  # go through every status, so missing ones show 0
        count = counts.get(value, 0)
        percent = round(count * 100 / total) if total else 0
        by_status.append({'value': value, 'label': label, 'count': count, 'percent': percent})

    context = {
        'total': total,
        'finished': counts.get(Book.Status.FINISHED, 0),
        'avg_rating': averages['avg_rating'],
        'added_this_year': books.filter(added_on__year=timezone.now().year).count(),
        'by_status': by_status,
        # rating__isnull=False: only rated books. '-rating' = highest first.
        'top_rated': books.filter(rating__isnull=False).order_by('-rating', 'title')[:5],
        'top_authors': books.values('author').annotate(count=Count('id')).order_by('-count', 'author')[:5],
    }
    return render(request, 'books/stats.html', context)


def get_own_book(request, pk):
    """Find a book that belongs to the logged-in user.

    Someone else's book gives "404 Not Found", exactly as if it did not exist,
    so users cannot see or change each other's books by guessing URLs.
    """
    return get_object_or_404(Book, pk=pk, owner=request.user)


@login_required
def book_detail(request, pk):
    """Show one book. `pk` (primary key) comes from the URL, e.g. /books/3/."""
    book = get_own_book(request, pk)
    return render(request, 'books/book_detail.html', {'book': book})


@login_required
def book_create(request):
    """Add a new book.

    GET  -> show an empty form
    POST -> the form was submitted: check it, save it, go to the new book
    """
    if request.method == 'POST':
        form = BookForm(request.POST)  # fill the form with what the user typed
        if form.is_valid():            # runs all checks (required fields, rating 1-5, ...)
            # commit=False: build the Book but don't save yet, so we can set the owner.
            # The owner is NOT a form field: users must not choose who owns a book.
            book = form.save(commit=False)
            book.owner = request.user
            book.save()
            messages.success(request, f'"{book.title}" was added.')
            return redirect('book_detail', pk=book.pk)
        # If not valid, we fall through and show the form again, with error messages
    else:
        form = BookForm()
    return render(request, 'books/book_form.html', {'form': form, 'page_title': 'Add a book'})


@login_required
def book_update(request, pk):
    """Edit an existing book. Same as create, but the form starts filled in."""
    book = get_own_book(request, pk)
    if request.method == 'POST':
        form = BookForm(request.POST, instance=book)  # instance= means "update this book"
        if form.is_valid():
            form.save()
            messages.success(request, f'"{book.title}" was updated.')
            return redirect('book_detail', pk=book.pk)
    else:
        form = BookForm(instance=book)
    return render(request, 'books/book_form.html', {'form': form, 'page_title': f'Edit "{book.title}"'})


@login_required
def book_delete(request, pk):
    """Delete a book. GET asks "are you sure?", only POST really deletes."""
    book = get_own_book(request, pk)
    if request.method == 'POST':
        title = book.title
        book.delete()
        messages.success(request, f'"{title}" was deleted.')
        return redirect('book_list')
    return render(request, 'books/book_confirm_delete.html', {'book': book})
