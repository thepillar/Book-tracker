from django.contrib.auth import get_user_model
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


class BookAdminTests(TestCase):
    def setUp(self):
        # This user exists only in the temporary test database
        User = get_user_model()
        admin_user = User.objects.create_superuser('testadmin', 'admin@example.com', 'test-pass-123')
        self.client.force_login(admin_user)
        Book.objects.create(title='Things Fall Apart', author='Chinua Achebe')

    def test_book_list_in_admin(self):
        response = self.client.get('/admin/books/book/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Things Fall Apart')

    def test_admin_search(self):
        response = self.client.get('/admin/books/book/', {'q': 'Achebe'})
        self.assertContains(response, 'Things Fall Apart')
        response = self.client.get('/admin/books/book/', {'q': 'Tolkien'})
        self.assertNotContains(response, 'Things Fall Apart')

    def test_admin_needs_login(self):
        self.client.logout()
        response = self.client.get('/admin/books/book/')
        self.assertEqual(response.status_code, 302)  # redirected to the login page
