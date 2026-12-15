from django.shortcuts import get_object_or_404, render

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
