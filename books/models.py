"""Database models for academic book listings and catalog management."""

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import F, Q
from django.templatetags.static import static
from django.urls import reverse
from django.utils import timezone

from .validators import (
    book_cover_upload_path,
    validate_book_cover,
    validate_isbn,
    validate_non_empty_text,
)


class Book(models.Model):
    """Academic textbook, manual, or study resource listed by a housing resident."""

    class Subject(models.TextChoices):
        COMPUTER_SCIENCE = "computer_science", "Computer Science & AI"
        MATHEMATICS = "mathematics", "Mathematics & Statistics"
        ENGINEERING = "engineering", "Engineering & Electronics"
        PHYSICS = "physics", "Physics & Natural Sciences"
        ECONOMICS = "economics", "Economics & Management"
        HUMANITIES = "humanities", "Humanities & Social Sciences"
        EXAM_PREP = "exam_prep", "Examination Guides & Prep"
        OTHER = "other", "Other Academic Resources"

    class ResourceType(models.TextChoices):
        TEXTBOOK = "textbook", "Academic Textbook"
        REFERENCE = "reference", "Reference Manual"
        EXAM_GUIDE = "exam_guide", "Exam Preparation Guide"
        MONOGRAPH = "monograph", "Research Monograph / Notes"

    class Condition(models.TextChoices):
        LIKE_NEW = "like_new", "Like New"
        GOOD = "good", "Good"
        FAIR = "fair", "Fair"
        ANNOTATED = "annotated", "Annotated / Study Notes Included"

    class ListingType(models.TextChoices):
        LEND = "lend", "Lend Only"
        EXCHANGE = "exchange", "Exchange Only"
        BOTH = "both", "Lend or Exchange"

    class AvailabilityStatus(models.TextChoices):
        AVAILABLE = "available", "Available"
        RESERVED = "reserved", "Reserved"
        LENT_OUT = "lent_out", "Lent Out"
        UNAVAILABLE = "unavailable", "Unavailable"

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="books",
    )
    title = models.CharField(
        max_length=200,
        validators=[validate_non_empty_text],
    )
    author = models.CharField(
        max_length=150,
        validators=[validate_non_empty_text],
    )
    isbn = models.CharField(
        max_length=17,
        db_index=True,
        validators=[validate_isbn],
        help_text="Valid 10-digit or 13-digit ISBN (hyphens allowed).",
    )
    edition = models.PositiveSmallIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(100)],
        help_text="Edition number between 1 and 100.",
    )
    publisher = models.CharField(max_length=120, blank=True)
    publication_year = models.PositiveSmallIntegerField(
        blank=True,
        null=True,
        validators=[MinValueValidator(1800), MaxValueValidator(2035)],
    )
    subject = models.CharField(
        max_length=40,
        choices=Subject.choices,
        default=Subject.COMPUTER_SCIENCE,
        db_index=True,
    )
    resource_type = models.CharField(
        max_length=30,
        choices=ResourceType.choices,
        default=ResourceType.TEXTBOOK,
    )
    condition = models.CharField(
        max_length=20,
        choices=Condition.choices,
        default=Condition.GOOD,
    )
    listing_type = models.CharField(
        max_length=20,
        choices=ListingType.choices,
        default=ListingType.BOTH,
    )
    total_copies = models.PositiveSmallIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(20)],
        help_text="Total copies offered (1–20).",
    )
    available_copies = models.PositiveSmallIntegerField(
        default=1,
        validators=[MinValueValidator(0), MaxValueValidator(20)],
        help_text="Currently available copies (0–20).",
    )
    availability_status = models.CharField(
        max_length=20,
        choices=AvailabilityStatus.choices,
        default=AvailabilityStatus.AVAILABLE,
        db_index=True,
    )
    pickup_location = models.CharField(
        max_length=120,
        blank=True,
        help_text="Optional hall lobby or common room pickup point.",
    )
    description = models.TextField(
        max_length=2000,
        help_text="Summarize topics covered, condition notes, or exchange preferences.",
    )
    cover_image = models.ImageField(
        upload_to=book_cover_upload_path,
        validators=[validate_book_cover],
        blank=True,
        null=True,
        help_text="Optional cover image (JPG, JPEG, PNG, or WEBP up to 3 MB).",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Academic Book"
        verbose_name_plural = "Academic Books"
        constraints = [
            models.CheckConstraint(
                condition=Q(total_copies__gte=1) & Q(total_copies__lte=20),
                name="book_total_copies_range",
            ),
            models.CheckConstraint(
                condition=Q(available_copies__gte=0)
                & Q(available_copies__lte=F("total_copies")),
                name="book_available_lte_total",
            ),
            models.CheckConstraint(
                condition=Q(edition__gte=1) & Q(edition__lte=100),
                name="book_edition_range",
            ),
        ]

    def __str__(self):
        return f"{self.title} ({self.edition}e) — {self.author}"

    def clean(self):
        super().clean()
        errors = {}

        if not self.title or not self.title.strip():
            errors["title"] = "Book title cannot be empty."
        else:
            self.title = self.title.strip()

        if not self.author or not self.author.strip():
            errors["author"] = "Author name cannot be empty."
        else:
            self.author = self.author.strip()

        if (
            self.available_copies is not None
            and self.total_copies is not None
            and self.available_copies > self.total_copies
        ):
            errors["available_copies"] = (
                "Available copies cannot exceed total copies."
            )

        if (
            self.availability_status == self.AvailabilityStatus.AVAILABLE
            and self.available_copies == 0
        ):
            errors["availability_status"] = (
                "Status cannot be 'Available' when available copies is 0."
            )

        if self.publication_year is not None:
            max_year = timezone.now().year + 1
            if self.publication_year > max_year:
                errors["publication_year"] = (
                    f"Publication year cannot be greater than {max_year}."
                )

        if errors:
            raise ValidationError(errors)

    def get_absolute_url(self):
        return reverse("books:book_detail", kwargs={"pk": self.pk})

    @property
    def cover_url(self):
        if self.cover_image and hasattr(self.cover_image, "url"):
            return self.cover_image.url
        return static("img/default-book-cover.svg")

    @property
    def is_requestable(self):
        return (
            self.availability_status
            in {self.AvailabilityStatus.AVAILABLE, self.AvailabilityStatus.RESERVED}
            and self.available_copies > 0
        )

    @property
    def status_badge_class(self):
        mapping = {
            self.AvailabilityStatus.AVAILABLE: "status-badge-available",
            self.AvailabilityStatus.RESERVED: "status-badge-reserved",
            self.AvailabilityStatus.LENT_OUT: "status-badge-lent",
            self.AvailabilityStatus.UNAVAILABLE: "status-badge-unavailable",
        }
        return mapping.get(self.availability_status, "status-badge-unavailable")
