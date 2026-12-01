"""URL patterns for requests app."""

from django.urls import path

from . import views

app_name = "requests"

urlpatterns = [
    path("inbox/", views.request_inbox_view, name="inbox"),
    path(
        "book/<int:book_pk>/inquire/",
        views.create_borrow_request_view,
        name="create_request",
    ),
    path("<int:pk>/respond/", views.respond_request_view, name="respond_request"),
    path("<int:pk>/cancel/", views.cancel_request_view, name="cancel_request"),
]
