"""Admin configuration for requests app."""

from django.contrib import admin

from .models import BorrowRequest


@admin.register(BorrowRequest)
class BorrowRequestAdmin(admin.ModelAdmin):
    list_display = (
        "book",
        "requester",
        "request_type",
        "duration_days",
        "preferred_pickup_date",
        "status",
        "created_at",
    )
    list_filter = ("request_type", "status")
    search_fields = ("book__title", "requester__username", "proposed_exchange_book")
    readonly_fields = ("created_at", "updated_at")
