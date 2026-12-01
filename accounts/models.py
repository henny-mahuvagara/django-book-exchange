"""Database models for resident user profiles."""

from django.conf import settings
from django.core.validators import RegexValidator
from django.db import models
from django.templatetags.static import static

from .validators import avatar_upload_path, validate_avatar_image


class UserProfile(models.Model):
    """Academic and residential profile linked 1-to-1 with Django's User model."""

    PROGRAM_CHOICES = [
        ("msc", "M.Sc. / Postgraduate Science"),
        ("mtech", "M.Tech. / M.E."),
        ("ma", "M.A. / Humanities"),
        ("phd", "Ph.D. / Doctoral Research"),
        ("mba", "M.B.A. / Management"),
        ("other", "Other Postgraduate Program"),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    student_id = models.CharField(
        max_length=30,
        blank=True,
        validators=[
            RegexValidator(
                regex=r"^[A-Za-z0-9\-/]*$",
                message="Student ID may contain only letters, numbers, hyphens, and slashes.",
            )
        ],
        help_text="Optional university or housing resident ID.",
    )
    program = models.CharField(
        max_length=20,
        choices=PROGRAM_CHOICES,
        default="msc",
    )
    department = models.CharField(
        max_length=120,
        blank=True,
        help_text="e.g., Computer Science & Engineering",
    )
    hall_or_block = models.CharField(
        max_length=80,
        blank=True,
        help_text="Residential hall, wing, or hostel block.",
    )
    room_number = models.CharField(max_length=20, blank=True)
    bio = models.TextField(
        max_length=500,
        blank=True,
        help_text="Share your research interests or preferred exchange hours.",
    )
    avatar = models.ImageField(
        upload_to=avatar_upload_path,
        validators=[validate_avatar_image],
        blank=True,
        null=True,
        help_text="JPG, JPEG, or PNG up to 2 MB.",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["user__username"]
        verbose_name = "User Profile"
        verbose_name_plural = "User Profiles"

    def __str__(self):
        return f"{self.user.username} Profile"

    @property
    def display_name(self):
        full_name = self.user.get_full_name().strip()
        return full_name if full_name else self.user.username

    @property
    def avatar_url(self):
        """Return uploaded avatar URL or default static SVG avatar."""
        if self.avatar and hasattr(self.avatar, "url"):
            return self.avatar.url
        return static("img/default-avatar.svg")
