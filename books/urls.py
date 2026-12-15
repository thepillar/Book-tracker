from django.urls import path

from . import views

urlpatterns = [
    # '' means the root address: http://127.0.0.1:8000/
    path('', views.home, name='home'),
    path('books/', views.book_list, name='book_list'),
    # <int:pk> captures a number from the URL and passes it to the view as `pk`
    path('books/<int:pk>/', views.book_detail, name='book_detail'),
]
