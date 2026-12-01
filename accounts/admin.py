"""Admin configuration for accounts app."""

from django.contrib import admin

from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "program", "department", "hall_or_block", "updated_at")
    search_fields = ("user__username", "user__email", "department", "student_id")
    list_filter = ("program",)
