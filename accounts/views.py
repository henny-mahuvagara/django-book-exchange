"""Views for user authentication and profile management."""

from django.contrib import messages
from django.contrib.auth import get_user_model, login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import get_object_or_404, redirect, render

from books.models import Book
from requests.models import BorrowRequest

from .forms import (
    UserLoginForm,
    UserProfileUpdateForm,
    UserRegistrationForm,
    UserUpdateForm,
)
from .models import UserProfile

User = get_user_model()


def register_view(request):
    """Register a new resident user and sign them in."""
    if request.user.is_authenticated:
        return redirect("accounts:profile")

    if request.method == "POST":
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(
                request,
                f"Welcome to the Academic Book Exchange Hub, {user.first_name}!",
            )
            return redirect("accounts:profile")
    else:
        form = UserRegistrationForm()

    return render(request, "accounts/register.html", {"form": form})


class CustomLoginView(LoginView):
    """Resident login view using custom Bootstrap form."""

    template_name = "accounts/login.html"
    authentication_form = UserLoginForm
    redirect_authenticated_user = True

    def form_valid(self, form):
        messages.success(
            self.request,
            f"Signed in as {form.get_user().username}.",
        )
        return super().form_valid(form)


class CustomLogoutView(LogoutView):
    """POST-only logout view with user feedback message."""

    def post(self, request, *args, **kwargs):
        messages.info(request, "You have been signed out safely.")
        return super().post(request, *args, **kwargs)


@login_required
def profile_view(request):
    """Display the authenticated user's profile dashboard and activity summary."""
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    user_books = Book.objects.filter(owner=request.user).order_by("-created_at")
    incoming_pending = BorrowRequest.objects.filter(
        book__owner=request.user, status=BorrowRequest.Status.PENDING
    ).count()
    outgoing_count = BorrowRequest.objects.filter(requester=request.user).count()

    context = {
        "profile": profile,
        "user_books": user_books[:6],
        "total_books_count": user_books.count(),
        "available_books_count": user_books.filter(
            availability_status=Book.AvailabilityStatus.AVAILABLE
        ).count(),
        "incoming_pending_count": incoming_pending,
        "outgoing_count": outgoing_count,
    }
    return render(request, "accounts/profile.html", context)


@login_required
def profile_edit_view(request):
    """Edit user details and upload or update profile avatar."""
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    old_avatar = profile.avatar.name if profile.avatar else None

    if request.method == "POST":
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = UserProfileUpdateForm(
            request.POST, request.FILES, instance=profile
        )
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            updated_profile = profile_form.save(commit=False)

            if profile_form.cleaned_data.get("remove_avatar") and not request.FILES.get(
                "avatar"
            ):
                if updated_profile.avatar:
                    updated_profile.avatar.delete(save=False)
                updated_profile.avatar = None
            elif request.FILES.get("avatar") and old_avatar:
                # Delete replaced avatar file from storage cleanly
                profile.avatar.storage.delete(old_avatar)

            updated_profile.save()
            messages.success(request, "Your profile has been updated.")
            return redirect("accounts:profile")
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = UserProfileUpdateForm(instance=profile)

    return render(
        request,
        "accounts/profile_edit.html",
        {
            "profile": profile,
            "user_form": user_form,
            "profile_form": profile_form,
        },
    )


def resident_profile_view(request, username):
    """Public view of a resident's academic profile and available book listings."""
    resident = get_object_or_404(User, username=username)
    profile, _ = UserProfile.objects.get_or_create(user=resident)
    listings = Book.objects.filter(owner=resident).order_by("-created_at")

    return render(
        request,
        "accounts/resident_profile.html",
        {
            "resident": resident,
            "profile": profile,
            "listings": listings,
        },
    )
