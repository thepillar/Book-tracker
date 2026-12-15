from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BookForm
from .models import Book


def home(request):
    """Show the home page of the Book Tracker."""
    context = {'book_count': Book.objects.count()}
    return render(request, 'books/home.html', context)


def book_list(request):
    """Show all books."""
    books = Book.objects.all()  # ordered newest first (see Meta.ordering in models.py)
    return render(request, 'books/book_list.html', {'books': books})


def book_detail(request, pk):
    """Show one book. `pk` (primary key) comes from the URL, e.g. /books/3/."""
    # If no book has this pk, show a "404 Not Found" page instead of crashing
    book = get_object_or_404(Book, pk=pk)
    return render(request, 'books/book_detail.html', {'book': book})


def book_create(request):
    """Add a new book.

    GET  -> show an empty form
    POST -> the form was submitted: check it, save it, go to the new book
    """
    if request.method == 'POST':
        form = BookForm(request.POST)  # fill the form with what the user typed
        if form.is_valid():            # runs all checks (required fields, rating 1-5, ...)
            book = form.save()         # creates the Book in the database
            messages.success(request, f'"{book.title}" was added.')
            return redirect('book_detail', pk=book.pk)
        # If not valid, we fall through and show the form again, with error messages
    else:
        form = BookForm()
    return render(request, 'books/book_form.html', {'form': form, 'page_title': 'Add a book'})


def book_update(request, pk):
    """Edit an existing book. Same as create, but the form starts filled in."""
    book = get_object_or_404(Book, pk=pk)
    if request.method == 'POST':
        form = BookForm(request.POST, instance=book)  # instance= means "update this book"
        if form.is_valid():
            form.save()
            messages.success(request, f'"{book.title}" was updated.')
            return redirect('book_detail', pk=book.pk)
    else:
        form = BookForm(instance=book)
    return render(request, 'books/book_form.html', {'form': form, 'page_title': f'Edit "{book.title}"'})


def book_delete(request, pk):
    """Delete a book. GET asks "are you sure?", only POST really deletes."""
    book = get_object_or_404(Book, pk=pk)
    if request.method == 'POST':
        title = book.title
        book.delete()
        messages.success(request, f'"{title}" was deleted.')
        return redirect('book_list')
    return render(request, 'books/book_confirm_delete.html', {'book': book})
