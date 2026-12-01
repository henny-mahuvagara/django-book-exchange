"""URL patterns for books app."""

from django.urls import path

from . import views

app_name = "books"

urlpatterns = [
    path("", views.book_list_view, name="book_list"),
    path("my-books/", views.my_books_view, name="my_books"),
    path("create/", views.book_create_view, name="book_create"),
    path("<int:pk>/", views.book_detail_view, name="book_detail"),
    path("<int:pk>/edit/", views.book_update_view, name="book_update"),
    path("<int:pk>/delete/", views.book_delete_view, name="book_delete"),
]
