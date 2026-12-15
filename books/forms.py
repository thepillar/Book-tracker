from django import forms

from .models import Book


class BookForm(forms.ModelForm):
    """A form built from the Book model: Django creates one input per field."""

    class Meta:
        model = Book
        # added_on is left out: Django fills it in by itself
        fields = ['title', 'author', 'status', 'rating', 'notes']
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 4}),
        }
        help_texts = {
            'rating': 'From 1 to 5. Leave empty if you have not finished the book.',
        }
