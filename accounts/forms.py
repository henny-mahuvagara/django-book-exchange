"""Forms for user registration, login, and profile management."""

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import UserProfile

User = get_user_model()


class UserRegistrationForm(UserCreationForm):
    """Registration form collecting core account and resident details."""

    first_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "e.g., Ananya"}
        ),
    )
    last_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "e.g., Sharma"}
        ),
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(
            attrs={"class": "form-control", "placeholder": "resident@university.edu"}
        ),
    )
    program = forms.ChoiceField(
        choices=UserProfile.PROGRAM_CHOICES,
        required=True,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    department = forms.CharField(
        max_length=120,
        required=True,
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "e.g., Computer Science"}
        ),
    )
    hall_or_block = forms.CharField(
        max_length=80,
        required=True,
        label="Hostel / Housing Block",
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "e.g., Turing Block B"}
        ),
    )

    class Meta:
        model = User
        fields = (
            "username",
            "first_name",
            "last_name",
            "email",
            "password1",
            "password2",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs.update(
            {"class": "form-control", "placeholder": "Choose a unique username"}
        )
        self.fields["password1"].widget.attrs.update(
            {"class": "form-control", "placeholder": "Minimum 8 characters"}
        )
        self.fields["password2"].widget.attrs.update(
            {"class": "form-control", "placeholder": "Re-enter your password"}
        )

    def clean_email(self):
        email = self.cleaned_data.get("email", "").strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "An account with this email address is already registered."
            )
        return email

    def clean_first_name(self):
        val = self.cleaned_data.get("first_name", "").strip()
        if not val:
            raise forms.ValidationError("First name cannot be blank.")
        return val

    def clean_last_name(self):
        val = self.cleaned_data.get("last_name", "").strip()
        if not val:
            raise forms.ValidationError("Last name cannot be blank.")
        return val

    def clean_department(self):
        val = self.cleaned_data.get("department", "").strip()
        if not val:
            raise forms.ValidationError("Please specify your academic department.")
        return val

    def clean_hall_or_block(self):
        val = self.cleaned_data.get("hall_or_block", "").strip()
        if not val:
            raise forms.ValidationError("Please specify your housing hall or block.")
        return val

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]
        if commit:
            user.save()
            profile, _ = UserProfile.objects.get_or_create(user=user)
            profile.program = self.cleaned_data["program"]
            profile.department = self.cleaned_data["department"]
            profile.hall_or_block = self.cleaned_data["hall_or_block"]
            profile.save()
        return user


class UserLoginForm(AuthenticationForm):
    """Bootstrap-styled authentication form."""

    username = forms.CharField(
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Enter your username",
                "autofocus": True,
            }
        )
    )
    password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": "Enter your password",
            }
        )
    )


class UserUpdateForm(forms.ModelForm):
    """Update core Django User account fields."""

    first_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    last_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={"class": "form-control"}),
    )

    class Meta:
        model = User
        fields = ("first_name", "last_name", "email")

    def clean_email(self):
        email = self.cleaned_data.get("email", "").strip().lower()
        qs = User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError("This email is already in use by another account.")
        return email


class UserProfileUpdateForm(forms.ModelForm):
    """Update UserProfile metadata and avatar image."""

    remove_avatar = forms.BooleanField(
        required=False,
        label="Reset to default avatar",
        widget=forms.CheckboxInput(attrs={"class": "form-check-input"}),
    )

    class Meta:
        model = UserProfile
        fields = (
            "student_id",
            "program",
            "department",
            "hall_or_block",
            "room_number",
            "bio",
            "avatar",
        )
        widgets = {
            "student_id": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "e.g., PG-2026-041"}
            ),
            "program": forms.Select(attrs={"class": "form-select"}),
            "department": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "e.g., Computer Science"}
            ),
            "hall_or_block": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "e.g., Block B, North Wing"}
            ),
            "room_number": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "e.g., B-304"}
            ),
            "bio": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Research area, preferred book pickup times, etc.",
                }
            ),
            "avatar": forms.FileInput(
                attrs={
                    "class": "form-control",
                    "accept": ".jpg,.jpeg,.png,image/jpeg,image/png",
                }
            ),
        }
