"""URL configuration for book_exchange project."""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve

from books.views import home_view

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", home_view, name="home"),
    path("accounts/", include("accounts.urls", namespace="accounts")),
    path("books/", include("books.urls", namespace="books")),
    path("requests/", include("requests.urls", namespace="requests")),
]

# Serve uploaded media files locally and when using a persistent mounted disk in production
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
else:
    urlpatterns += [
        re_path(
            r"^media/(?P<path>.*)$",
            serve,
            {"document_root": settings.MEDIA_ROOT},
        ),
    ]

# Custom error handlers
handler400 = "book_exchange.views.bad_request_view"
handler403 = "book_exchange.views.permission_denied_view"
handler404 = "book_exchange.views.page_not_found_view"
handler500 = "book_exchange.views.server_error_view"
