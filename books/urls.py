from django.urls import path

from . import views

urlpatterns = [
    # '' means the root address: http://127.0.0.1:8000/
    path('', views.home, name='home'),
    path('accounts/signup/', views.signup, name='signup'),
    path('books/', views.book_list, name='book_list'),
    path('stats/', views.stats, name='stats'),
    path('books/add/', views.book_create, name='book_create'),
    # <int:pk> captures a number from the URL and passes it to the view as `pk`
    path('books/<int:pk>/', views.book_detail, name='book_detail'),
    path('books/<int:pk>/edit/', views.book_update, name='book_update'),
    path('books/<int:pk>/delete/', views.book_delete, name='book_delete'),
]
