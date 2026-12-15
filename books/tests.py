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


class BookSearchTests(TestCase):
    def setUp(self):
        Book.objects.create(title='Things Fall Apart', author='Chinua Achebe', status='finished')
        Book.objects.create(title='Arrow of God', author='Chinua Achebe', status='reading')
        Book.objects.create(title='The Hobbit', author='J. R. R. Tolkien', status='want')

    def get_list(self, **params):
        return self.client.get(reverse('book_list'), params)

    def test_no_filter_shows_all(self):
        response = self.get_list()
        self.assertContains(response, '3 books found')

    def test_filter_by_status(self):
        response = self.get_list(status='reading')
        self.assertContains(response, 'Arrow of God')
        self.assertNotContains(response, 'Things Fall Apart')
        self.assertNotContains(response, 'The Hobbit')

    def test_search_by_author_ignores_case(self):
        response = self.get_list(q='achebe')
        self.assertContains(response, '2 books found')
        self.assertNotContains(response, 'The Hobbit')

    def test_search_by_title(self):
        response = self.get_list(q='hobbit')
        self.assertContains(response, '1 book found')
        self.assertContains(response, 'The Hobbit')

    def test_search_and_status_together(self):
        response = self.get_list(q='achebe', status='finished')
        self.assertContains(response, 'Things Fall Apart')
        self.assertNotContains(response, 'Arrow of God')

    def test_unknown_status_is_ignored(self):
        response = self.get_list(status='nonsense')
        self.assertContains(response, '3 books found')

    def test_no_match_message_and_form_keeps_values(self):
        response = self.get_list(q='harry', status='want')
        self.assertContains(response, 'No books match your search')
        self.assertContains(response, 'value="harry"')
        self.assertContains(response, '<option value="want" selected>Want to read</option>', html=True)


class BookFormTests(TestCase):
    def setUp(self):
        self.book = Book.objects.create(title='Old title', author='Someone')

    def test_add_page_shows_form(self):
        response = self.client.get(reverse('book_create'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'csrfmiddlewaretoken')
        self.assertContains(response, 'name="title"')

    def test_add_book(self):
        response = self.client.post(reverse('book_create'), {
            'title': 'Purple Hibiscus', 'author': 'Chimamanda Ngozi Adichie',
            'status': 'reading', 'rating': '', 'notes': '',
        }, follow=True)  # follow=True: also load the page we are redirected to
        new_book = Book.objects.get(title='Purple Hibiscus')
        self.assertRedirects(response, reverse('book_detail', args=[new_book.pk]))
        self.assertContains(response, 'was added')

    def test_add_book_with_missing_title_shows_error(self):
        response = self.client.post(reverse('book_create'), {
            'title': '', 'author': 'Someone', 'status': 'want',
        })
        self.assertEqual(response.status_code, 200)  # form shown again, no redirect
        self.assertContains(response, 'This field is required')
        self.assertEqual(Book.objects.count(), 1)  # nothing new saved

    def test_add_book_with_bad_rating_shows_error(self):
        self.client.post(reverse('book_create'), {
            'title': 'X', 'author': 'Y', 'status': 'finished', 'rating': '9',
        })
        self.assertFalse(Book.objects.filter(title='X').exists())

    def test_edit_page_is_filled_in(self):
        response = self.client.get(reverse('book_update', args=[self.book.pk]))
        self.assertContains(response, 'value="Old title"')

    def test_edit_book(self):
        self.client.post(reverse('book_update', args=[self.book.pk]), {
            'title': 'New title', 'author': 'Someone', 'status': 'finished', 'rating': '4',
        })
        self.book.refresh_from_db()  # reload from the database
        self.assertEqual(self.book.title, 'New title')
        self.assertEqual(self.book.rating, 4)

    def test_delete_get_only_asks(self):
        response = self.client.get(reverse('book_delete', args=[self.book.pk]))
        self.assertContains(response, 'Delete "Old title"?')
        self.assertTrue(Book.objects.filter(pk=self.book.pk).exists())

    def test_delete_post_deletes(self):
        response = self.client.post(reverse('book_delete', args=[self.book.pk]))
        self.assertRedirects(response, reverse('book_list'))
        self.assertFalse(Book.objects.filter(pk=self.book.pk).exists())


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
