from django.core.exceptions import ValidationError
from django.test import TestCase

from .models import Book


class BookModelTests(TestCase):
    """Run with: python manage.py test"""

    def test_new_book_defaults(self):
        book = Book.objects.create(title='Things Fall Apart', author='Chinua Achebe')
        self.assertEqual(book.status, Book.Status.WANT_TO_READ)
        self.assertIsNone(book.rating)
        self.assertEqual(str(book), 'Things Fall Apart by Chinua Achebe')

    def test_rating_must_be_between_1_and_5(self):
        book = Book(title='Test', author='Someone', rating=6)
        with self.assertRaises(ValidationError):
            book.full_clean()  # full_clean() runs the validators

    def test_home_page_loads(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Book Tracker')
