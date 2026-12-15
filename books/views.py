from django.shortcuts import render


def home(request):
    """Show the home page of the Book Tracker."""
    return render(request, 'books/home.html')
