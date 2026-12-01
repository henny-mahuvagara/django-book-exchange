"""Admin configuration for books app."""

from django.contrib import admin

from .models import Book


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "author",
        "isbn",
        "edition",
        "subject",
        "availability_status",
        "available_copies",
        "total_copies",
        "owner",
        "created_at",
    )
    list_filter = ("subject", "availability_status", "listing_type", "condition")
    search_fields = ("title", "author", "isbn", "owner__username")
    readonly_fields = ("created_at", "updated_at")
