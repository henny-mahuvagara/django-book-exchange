"""Forms for borrowing/exchange inquiries and owner responses."""

from django import forms
from django.utils import timezone

from books.models import Book

from .models import BorrowRequest


class BorrowRequestForm(forms.ModelForm):
    """Form for submitting a borrowing or exchange inquiry on a book listing."""

    class Meta:
        model = BorrowRequest
        fields = (
            "request_type",
            "duration_days",
            "preferred_pickup_date",
            "proposed_exchange_book",
            "message",
        )
        widgets = {
            "request_type": forms.Select(attrs={"class": "form-select", "required": True}),
            "duration_days": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "min": 1,
                    "max": 90,
                    "required": True,
                }
            ),
            "preferred_pickup_date": forms.DateInput(
                attrs={
                    "class": "form-control",
                    "type": "date",
                    "required": True,
                }
            ),
            "proposed_exchange_book": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Required if proposing a book exchange",
                }
            ),
            "message": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "required": True,
                    "minlength": 10,
                    "placeholder": "Mention your course/exam context and preferred pickup slot...",
                }
            ),
        }

    def __init__(self, *args, book=None, requester=None, **kwargs):
        self.book = book
        self.requester = requester
        super().__init__(*args, **kwargs)

        today_str = timezone.localdate().isoformat()
        self.fields["preferred_pickup_date"].widget.attrs["min"] = today_str
        if not self.initial.get("preferred_pickup_date"):
            self.initial["preferred_pickup_date"] = today_str

        if book:
            if book.listing_type == Book.ListingType.LEND:
                self.fields["request_type"].choices = [
                    (BorrowRequest.RequestType.BORROW, "Borrow Request")
                ]
            elif book.listing_type == Book.ListingType.EXCHANGE:
                self.fields["request_type"].choices = [
                    (BorrowRequest.RequestType.EXCHANGE, "Book Exchange Proposal")
                ]

    def clean(self):
        cleaned_data = super().clean()
        if self.book:
            self.instance.book = self.book
        if self.requester:
            self.instance.requester = self.requester

        req_type = cleaned_data.get("request_type")
        proposed = (cleaned_data.get("proposed_exchange_book") or "").strip()
        if req_type == BorrowRequest.RequestType.EXCHANGE and not proposed:
            self.add_error(
                "proposed_exchange_book",
                "Please name the book you offer for exchange.",
            )

        if self.book:
            if self.book.listing_type == Book.ListingType.LEND and req_type == BorrowRequest.RequestType.EXCHANGE:
                self.add_error(
                    "request_type",
                    "This listing is marked as Lend Only.",
                )
            elif self.book.listing_type == Book.ListingType.EXCHANGE and req_type == BorrowRequest.RequestType.BORROW:
                self.add_error(
                    "request_type",
                    "This listing is marked as Exchange Only.",
                )

        pickup_date = cleaned_data.get("preferred_pickup_date")
        if pickup_date and pickup_date < timezone.localdate():
            self.add_error(
                "preferred_pickup_date",
                "Preferred pickup date cannot be in the past.",
            )

        msg = (cleaned_data.get("message") or "").strip()
        if len(msg) < 10:
            self.add_error(
                "message",
                "Please write at least 10 characters explaining your inquiry.",
            )

        return cleaned_data


class RequestResponseForm(forms.Form):
    """Form for listing owner to approve, decline, or mark a request returned."""

    ACTION_CHOICES = [
        ("approve", "Approve Request"),
        ("decline", "Decline Request"),
        ("return", "Mark as Returned"),
    ]

    action = forms.ChoiceField(choices=ACTION_CHOICES)
    owner_response_note = forms.CharField(
        required=False,
        max_length=500,
        widget=forms.TextInput(
            attrs={
                "class": "form-control form-control-sm",
                "placeholder": "Optional pickup room / note for requester...",
            }
        ),
    )
