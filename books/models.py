from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Book(models.Model):
    """One book in the tracker. Each Book becomes one row in the database table."""

    # The choices for "status". The first value is saved in the database,
    # the second is the readable label shown to people.
    class Status(models.TextChoices):
        WANT_TO_READ = 'want', 'Want to read'
        READING = 'reading', 'Reading'
        FINISHED = 'finished', 'Finished'

    # Who this book belongs to. ForeignKey = "many books can belong to one user".
    # on_delete=CASCADE: if the user is deleted, their books are deleted too.
    # related_name lets us write user.books.all() to get one user's books.
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='books',
    )
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=100)
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.WANT_TO_READ,
    )
    # Rating from 1 to 5. null/blank=True means it is optional
    # (you can't rate a book you haven't read yet).
    rating = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    notes = models.TextField(blank=True)
    added_on = models.DateTimeField(auto_now_add=True)  # set once, when the book is created

    class Meta:
        ordering = ['-added_on']  # newest books first

    def __str__(self):
        # How a book is shown as text, e.g. in the admin or the shell
        return f'{self.title} by {self.author}'
