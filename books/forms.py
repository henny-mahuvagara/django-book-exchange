"""Forms for creating, editing, and filtering academic book listings."""

from django import forms
from django.utils import timezone

from .models import Book
from .validators import normalize_isbn


class BookForm(forms.ModelForm):
    """Form for listing and updating academic books with full server & HTML5 validation."""

    remove_cover = forms.BooleanField(
        required=False,
        label="Remove current cover image",
        widget=forms.CheckboxInput(attrs={"class": "form-check-input"}),
    )

    class Meta:
        model = Book
        fields = (
            "title",
            "author",
            "isbn",
            "edition",
            "publisher",
            "publication_year",
            "subject",
            "resource_type",
            "condition",
            "listing_type",
            "total_copies",
            "available_copies",
            "availability_status",
            "pickup_location",
            "description",
            "cover_image",
        )
        widgets = {
            "title": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "e.g., Introduction to Algorithms",
                    "required": True,
                    "minlength": 2,
                    "maxlength": 200,
                }
            ),
            "author": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "e.g., Thomas H. Cormen et al.",
                    "required": True,
                    "minlength": 2,
                    "maxlength": 150,
                }
            ),
            "isbn": forms.TextInput(
                attrs={
                    "class": "form-control font-monospace",
                    "placeholder": "978-0-262-03384-8",
                    "required": True,
                    "maxlength": 17,
                    "pattern": r"[0-9Xx\-\s]{10,17}",
                    "title": "Enter a valid 10-digit or 13-digit ISBN (hyphens allowed).",
                }
            ),
            "edition": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "min": 1,
                    "max": 100,
                    "required": True,
                }
            ),
            "publisher": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "e.g., MIT Press",
                }
            ),
            "publication_year": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "min": 1800,
                    "max": timezone.now().year + 1,
                    "placeholder": "e.g., 2022",
                }
            ),
            "subject": forms.Select(attrs={"class": "form-select", "required": True}),
            "resource_type": forms.Select(
                attrs={"class": "form-select", "required": True}
            ),
            "condition": forms.Select(attrs={"class": "form-select", "required": True}),
            "listing_type": forms.Select(
                attrs={"class": "form-select", "required": True}
            ),
            "total_copies": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "min": 1,
                    "max": 20,
                    "required": True,
                }
            ),
            "available_copies": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "min": 0,
                    "max": 20,
                    "required": True,
                }
            ),
            "availability_status": forms.Select(
                attrs={"class": "form-select", "required": True}
            ),
            "pickup_location": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "e.g., Turing Block Reading Room",
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 4,
                    "required": True,
                    "minlength": 10,
                    "maxlength": 2000,
                    "placeholder": "Describe key chapters, annotations, or exchange preferences...",
                }
            ),
            "cover_image": forms.FileInput(
                attrs={
                    "class": "form-control",
                    "accept": ".jpg,.jpeg,.png,.webp,image/jpeg,image/png,image/webp",
                }
            ),
        }

    def clean_title(self):
        title = (self.cleaned_data.get("title") or "").strip()
        if len(title) < 2:
            raise forms.ValidationError(
                "Book title must contain at least 2 non-whitespace characters."
            )
        return title

    def clean_author(self):
        author = (self.cleaned_data.get("author") or "").strip()
        if len(author) < 2:
            raise forms.ValidationError(
                "Author name must contain at least 2 non-whitespace characters."
            )
        return author

    def clean_isbn(self):
        isbn = self.cleaned_data.get("isbn", "")
        return normalize_isbn(isbn)

    def clean_description(self):
        desc = (self.cleaned_data.get("description") or "").strip()
        if len(desc) < 10:
            raise forms.ValidationError(
                "Please provide a brief description of at least 10 characters."
            )
        return desc


class BookFilterForm(forms.Form):
    """Search and filter parameters for catalog browsing."""

    SORT_CHOICES = [
        ("newest", "Newest First"),
        ("title_asc", "Title (A–Z)"),
        ("edition_desc", "Highest Edition"),
        ("available_first", "Most Copies Available"),
    ]

    q = forms.CharField(
        required=False,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Search title, author, ISBN, or topic...",
                "aria-label": "Search catalog",
            }
        ),
    )
    subject = forms.ChoiceField(
        required=False,
        choices=[("", "All Subjects")] + list(Book.Subject.choices),
        widget=forms.Select(attrs={"class": "form-select", "aria-label": "Subject"}),
    )
    availability = forms.ChoiceField(
        required=False,
        choices=[("", "All Statuses")] + list(Book.AvailabilityStatus.choices),
        widget=forms.Select(
            attrs={"class": "form-select", "aria-label": "Availability"}
        ),
    )
    listing_type = forms.ChoiceField(
        required=False,
        choices=[("", "Lend & Exchange")] + list(Book.ListingType.choices),
        widget=forms.Select(
            attrs={"class": "form-select", "aria-label": "Listing Type"}
        ),
    )
    sort = forms.ChoiceField(
        required=False,
        choices=SORT_CHOICES,
        widget=forms.Select(attrs={"class": "form-select", "aria-label": "Sort by"}),
    )
