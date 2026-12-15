from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from .models import Book

User = get_user_model()

# All users below exist only in the temporary test database.
# Run the tests with: python manage.py test


class LoggedInTestCase(TestCase):
    """Base class: creates a user called 'amina' and logs her in before each test."""

    def setUp(self):
        self.user = User.objects.create_user('amina', password='test-pass-123')
        self.client.force_login(self.user)

    def make_book(self, owner=None, **fields):
        fields.setdefault('title', 'A book')
        fields.setdefault('author', 'An author')
        return Book.objects.create(owner=owner or self.user, **fields)


class BookModelTests(LoggedInTestCase):
    def test_new_book_defaults(self):
        book = self.make_book(title='Things Fall Apart', author='Chinua Achebe')
        self.assertEqual(book.status, Book.Status.WANT_TO_READ)
        self.assertIsNone(book.rating)
        self.assertEqual(str(book), 'Things Fall Apart by Chinua Achebe')

    def test_rating_must_be_between_1_and_5(self):
        book = Book(owner=self.user, title='Test', author='Someone', rating=6)
        with self.assertRaises(ValidationError):
            book.full_clean()  # full_clean() runs the validators


class HomePageTests(LoggedInTestCase):
    def test_home_shows_own_book_count(self):
        self.make_book()
        other = User.objects.create_user('bosco', password='test-pass-123')
        self.make_book(owner=other)
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'You have 1 book so far')

    def test_home_when_logged_out(self):
        self.client.logout()
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Book Tracker')
        self.assertContains(response, 'Sign up')


class AccountTests(TestCase):
    def test_signup_creates_user_and_logs_in(self):
        response = self.client.post(reverse('signup'), {
            'username': 'newreader',
            'password1': 'a-Strong-pass-2026',
            'password2': 'a-Strong-pass-2026',
        }, follow=True)
        self.assertRedirects(response, reverse('book_list'))
        self.assertTrue(User.objects.filter(username='newreader').exists())
        self.assertContains(response, 'Hello, newreader!')

    def test_signup_passwords_must_match(self):
        response = self.client.post(reverse('signup'), {
            'username': 'newreader', 'password1': 'a-Strong-pass-2026', 'password2': 'different-2026',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='newreader').exists())

    def test_login_and_logout(self):
        User.objects.create_user('amina', password='test-pass-123')
        response = self.client.post(reverse('login'), {'username': 'amina', 'password': 'test-pass-123'})
        self.assertRedirects(response, reverse('book_list'))
        response = self.client.post(reverse('logout'))
        self.assertRedirects(response, reverse('home'))

    def test_book_pages_need_login(self):
        for url in [reverse('book_list'), reverse('book_create'), reverse('book_detail', args=[1])]:
            response = self.client.get(url)
            self.assertRedirects(response, f"{reverse('login')}?next={url}")


class PrivacyTests(LoggedInTestCase):
    """Users must never see or change each other's books."""

    def setUp(self):
        super().setUp()
        self.other = User.objects.create_user('bosco', password='test-pass-123')
        self.others_book = self.make_book(owner=self.other, title="Bosco's secret book")

    def test_list_hides_other_users_books(self):
        self.make_book(title='My own book')
        response = self.client.get(reverse('book_list'))
        self.assertContains(response, 'My own book')
        self.assertNotContains(response, "Bosco&#x27;s secret book")
        self.assertNotContains(response, 'secret book')

    def test_cannot_open_edit_or_delete_other_users_book(self):
        pk = self.others_book.pk
        self.assertEqual(self.client.get(reverse('book_detail', args=[pk])).status_code, 404)
        self.assertEqual(self.client.get(reverse('book_update', args=[pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse('book_update', args=[pk]), {
            'title': 'Hacked', 'author': 'x', 'status': 'want',
        }).status_code, 404)
        self.assertEqual(self.client.post(reverse('book_delete', args=[pk])).status_code, 404)
        self.others_book.refresh_from_db()
        self.assertEqual(self.others_book.title, "Bosco's secret book")  # unchanged, not deleted


class BookPageTests(LoggedInTestCase):
    def setUp(self):
        super().setUp()
        self.book = self.make_book(
            title='Half of a Yellow Sun', author='Chimamanda Ngozi Adichie',
            status=Book.Status.FINISHED, rating=5, notes='Loved it.',
        )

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


class BookSearchTests(LoggedInTestCase):
    def setUp(self):
        super().setUp()
        self.make_book(title='Things Fall Apart', author='Chinua Achebe', status='finished')
        self.make_book(title='Arrow of God', author='Chinua Achebe', status='reading')
        self.make_book(title='The Hobbit', author='J. R. R. Tolkien', status='want')

    def get_list(self, **params):
        return self.client.get(reverse('book_list'), params)

    def test_no_filter_shows_all(self):
        self.assertContains(self.get_list(), '3 books found')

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
        self.assertContains(self.get_list(status='nonsense'), '3 books found')

    def test_no_match_message_and_form_keeps_values(self):
        response = self.get_list(q='harry', status='want')
        self.assertContains(response, 'No books match your search')
        self.assertContains(response, 'value="harry"')
        self.assertContains(response, '<option value="want" selected>Want to read</option>', html=True)


class BookFormTests(LoggedInTestCase):
    def setUp(self):
        super().setUp()
        self.book = self.make_book(title='Old title', author='Someone')

    def test_add_page_shows_form(self):
        response = self.client.get(reverse('book_create'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'csrfmiddlewaretoken')
        self.assertContains(response, 'name="title"')
        self.assertNotContains(response, 'name="owner"')  # users can't pick the owner

    def test_add_book_sets_owner(self):
        response = self.client.post(reverse('book_create'), {
            'title': 'Purple Hibiscus', 'author': 'Chimamanda Ngozi Adichie',
            'status': 'reading', 'rating': '', 'notes': '',
        }, follow=True)  # follow=True: also load the page we are redirected to
        new_book = Book.objects.get(title='Purple Hibiscus')
        self.assertEqual(new_book.owner, self.user)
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


class StatsTests(LoggedInTestCase):
    def test_stats_with_no_books(self):
        response = self.client.get(reverse('stats'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'nothing to count')

    def test_stats_numbers(self):
        self.make_book(title='Things Fall Apart', author='Chinua Achebe', status='finished', rating=5)
        self.make_book(title='Arrow of God', author='Chinua Achebe', status='finished', rating=4)
        self.make_book(title='The Hobbit', author='J. R. R. Tolkien', status='reading')
        self.make_book(title='Dune', author='Frank Herbert', status='want')
        # Another user's book must not be counted
        other = User.objects.create_user('bosco', password='test-pass-123')
        self.make_book(owner=other, title='Not mine', author='Someone', status='finished', rating=1)

        response = self.client.get(reverse('stats'))
        context = response.context  # the dictionary the view passed to the template
        self.assertEqual(context['total'], 4)
        self.assertEqual(context['finished'], 2)
        self.assertEqual(context['added_this_year'], 4)
        self.assertEqual(context['avg_rating'], 4.5)  # (5 + 4) / 2, unrated books skipped
        finished_row = next(row for row in context['by_status'] if row['value'] == 'finished')
        self.assertEqual(finished_row['count'], 2)
        self.assertEqual(finished_row['percent'], 50)
        self.assertEqual([b.title for b in context['top_rated']], ['Things Fall Apart', 'Arrow of God'])
        self.assertEqual(context['top_authors'][0], {'author': 'Chinua Achebe', 'count': 2})
        self.assertContains(response, '4.5')
        self.assertNotContains(response, 'Not mine')

    def test_stats_needs_login(self):
        self.client.logout()
        response = self.client.get(reverse('stats'))
        self.assertEqual(response.status_code, 302)


class StaticFileTests(TestCase):
    def test_stylesheet_is_linked(self):
        response = self.client.get(reverse('home'))
        self.assertContains(response, '/static/books/style.css')


class BookAdminTests(TestCase):
    def setUp(self):
        admin_user = User.objects.create_superuser('testadmin', 'admin@example.com', 'test-pass-123')
        self.client.force_login(admin_user)
        Book.objects.create(owner=admin_user, title='Things Fall Apart', author='Chinua Achebe')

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
