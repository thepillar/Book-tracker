from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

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


class BookPageTests(TestCase):
    def setUp(self):
        self.book = Book.objects.create(
            title='Half of a Yellow Sun', author='Chimamanda Ngozi Adichie',
            status=Book.Status.FINISHED, rating=5, notes='Loved it.',
        )

    def test_home_shows_book_count(self):
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'You have 1 book so far')

    def test_list_shows_books_with_links(self):
        response = self.client.get(reverse('book_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Half of a Yellow Sun')
        self.assertContains(response, reverse('book_detail', args=[self.book.pk]))

    def test_empty_list_message(self):
        Book.objects.all().delete()
        response = self.client.get(reverse('book_list'))
        self.assertContains(response, 'No books yet')

    def test_detail_shows_book(self):
        response = self.client.get(reverse('book_detail', args=[self.book.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Chimamanda Ngozi Adichie')
        self.assertContains(response, 'Finished')
        self.assertContains(response, '5 / 5')
        self.assertContains(response, 'Loved it.')

    def test_detail_unknown_book_is_404(self):
        response = self.client.get(reverse('book_detail', args=[999]))
        self.assertEqual(response.status_code, 404)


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
