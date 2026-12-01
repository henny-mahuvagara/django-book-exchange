"""Database models for borrowing and book exchange inquiries."""

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q
from django.utils import timezone

from books.models import Book


class BorrowRequest(models.Model):
    """Represents a peer-to-peer borrowing or exchange inquiry for an academic book."""

    class RequestType(models.TextChoices):
        BORROW = "borrow", "Borrow Request"
        EXCHANGE = "exchange", "Book Exchange Proposal"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending Review"
        APPROVED = "approved", "Approved"
        DECLINED = "declined", "Declined"
        RETURNED = "returned", "Returned / Completed"
        CANCELLED = "cancelled", "Cancelled"

    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name="borrow_requests",
    )
    requester = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="sent_requests",
    )
    request_type = models.CharField(
        max_length=20,
        choices=RequestType.choices,
        default=RequestType.BORROW,
    )
    duration_days = models.PositiveSmallIntegerField(
        default=14,
        validators=[MinValueValidator(1), MaxValueValidator(90)],
        help_text="Requested borrowing duration in days (1–90).",
    )
    proposed_exchange_book = models.CharField(
        max_length=200,
        blank=True,
        help_text="Title & author of the book offered in exchange (required for exchanges).",
    )
    preferred_pickup_date = models.DateField(
        help_text="Preferred date to collect the book.",
    )
    message = models.TextField(
        max_length=1000,
        help_text="Introduce yourself, course need, and preferred pickup time.",
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
    )
    owner_response_note = models.TextField(
        max_length=500,
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Borrowing / Exchange Request"
        verbose_name_plural = "Borrowing & Exchange Requests"
        constraints = [
            models.CheckConstraint(
                condition=Q(duration_days__gte=1) & Q(duration_days__lte=90),
                name="borrow_request_duration_range",
            ),
        ]

    def __str__(self):
        return f"{self.get_request_type_display()} for '{self.book.title}' by {self.requester.username}"

    def clean(self):
        super().clean()
        errors = {}

        if self.book_id and self.requester_id and self.book.owner_id == self.requester_id:
            errors["requester"] = "You cannot submit a borrowing inquiry for your own listing."

        if (
            self.request_type == self.RequestType.EXCHANGE
            and not (self.proposed_exchange_book or "").strip()
        ):
            errors["proposed_exchange_book"] = (
                "Please specify the book you are proposing to exchange."
            )

        if self.preferred_pickup_date and self.preferred_pickup_date < timezone.localdate():
            errors["preferred_pickup_date"] = (
                "Preferred pickup date cannot be in the past."
            )

        if not (self.message or "").strip() or len(self.message.strip()) < 10:
            errors["message"] = (
                "Please include an inquiry message of at least 10 characters."
            )

        if errors:
            raise ValidationError(errors)

    @property
    def status_badge_class(self):
        mapping = {
            self.Status.PENDING: "status-badge-reserved",
            self.Status.APPROVED: "status-badge-available",
            self.Status.DECLINED: "status-badge-unavailable",
            self.Status.RETURNED: "status-badge-lent",
            self.Status.CANCELLED: "status-badge-unavailable",
        }
        return mapping.get(self.status, "status-badge-unavailable")
