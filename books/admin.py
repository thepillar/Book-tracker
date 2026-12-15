from django.contrib import admin

from .models import Book


@admin.register(Book)  # same as admin.site.register(Book, BookAdmin)
class BookAdmin(admin.ModelAdmin):
    # Columns shown in the list of books
    list_display = ('title', 'author', 'owner', 'status', 'rating', 'added_on')
    # Lets you change the status straight from the list, without opening the book
    list_editable = ('status',)
    # Filter box on the right side
    list_filter = ('status', 'rating', 'owner')
    # Search box at the top (searches these fields)
    search_fields = ('title', 'author')
    # Date links above the list (by year / month / day)
    date_hierarchy = 'added_on'
