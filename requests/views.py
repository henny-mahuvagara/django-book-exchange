"""Views for creating and managing borrowing and exchange inquiries."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from books.models import Book

from .forms import BorrowRequestForm, RequestResponseForm
from .models import BorrowRequest


@login_required
def create_borrow_request_view(request, book_pk):
    """Submit a borrowing or exchange inquiry for an academic book."""
    book = get_object_or_404(Book, pk=book_pk)

    if book.owner_id == request.user.id:
        raise PermissionDenied("You cannot submit a borrowing request for your own book.")

    if not book.is_requestable:
        messages.warning(
            request,
            "This book currently has no available copies for borrowing or exchange.",
        )
        return redirect("books:book_detail", pk=book.pk)

    already_open = BorrowRequest.objects.filter(
        book=book,
        requester=request.user,
        status__in=[BorrowRequest.Status.PENDING, BorrowRequest.Status.APPROVED],
    ).exists()
    if already_open:
        messages.info(
            request,
            "You already have an active inquiry for this book.",
        )
        return redirect("books:book_detail", pk=book.pk)

    if request.method == "POST":
        form = BorrowRequestForm(request.POST, book=book, requester=request.user)
        if form.is_valid():
            inquiry = form.save(commit=False)
            inquiry.book = book
            inquiry.requester = request.user
            inquiry.save()
            messages.success(
                request,
                f"Your inquiry for '{book.title}' has been sent to {book.owner.username}.",
            )
            return redirect("requests:inbox")
    else:
        form = BorrowRequestForm(book=book, requester=request.user)

    return render(
        request,
        "books/book_detail.html",
        {
            "book": book,
            "is_owner": False,
            "existing_request": None,
            "inquiry_form": form,
            "related_books": Book.objects.filter(subject=book.subject)
            .exclude(pk=book.pk)
            .order_by("-created_at")[:3],
        },
    )


@login_required
def request_inbox_view(request):
    """Display incoming inquiries for user's books and outgoing inquiries sent by user."""
    incoming_requests = (
        BorrowRequest.objects.select_related(
            "book", "requester", "requester__profile"
        )
        .filter(book__owner=request.user)
        .order_by("-created_at")
    )
    outgoing_requests = (
        BorrowRequest.objects.select_related(
            "book", "book__owner", "book__owner__profile"
        )
        .filter(requester=request.user)
        .order_by("-created_at")
    )

    return render(
        request,
        "requests/inbox.html",
        {
            "incoming_requests": incoming_requests,
            "outgoing_requests": outgoing_requests,
            "pending_incoming_count": incoming_requests.filter(
                status=BorrowRequest.Status.PENDING
            ).count(),
        },
    )


@login_required
@require_POST
def respond_request_view(request, pk):
    """Allow the book owner to approve, decline, or mark a request returned."""
    borrow_request = get_object_or_404(
        BorrowRequest.objects.select_related("book"), pk=pk
    )
    if borrow_request.book.owner_id != request.user.id:
        raise PermissionDenied("Only the book owner can respond to this request.")

    form = RequestResponseForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Invalid request action submitted.")
        return redirect("requests:inbox")

    action = form.cleaned_data["action"]
    note = form.cleaned_data["owner_response_note"].strip()

    with transaction.atomic():
        book = Book.objects.select_for_update().get(pk=borrow_request.book_id)
        req_obj = BorrowRequest.objects.select_for_update().get(pk=borrow_request.pk)

        if action == "approve":
            if req_obj.status != BorrowRequest.Status.PENDING:
                messages.warning(request, "Only pending requests can be approved.")
            elif book.available_copies < 1:
                messages.error(
                    request,
                    "No copies are currently available to approve this request.",
                )
            else:
                book.available_copies -= 1
                if book.available_copies == 0:
                    book.availability_status = Book.AvailabilityStatus.LENT_OUT
                book.save()
                req_obj.status = BorrowRequest.Status.APPROVED
                if note:
                    req_obj.owner_response_note = note
                req_obj.save()
                messages.success(
                    request,
                    f"Approved {req_obj.requester.username}'s request for '{book.title}'.",
                )

        elif action == "decline":
            if req_obj.status != BorrowRequest.Status.PENDING:
                messages.warning(request, "Only pending requests can be declined.")
            else:
                req_obj.status = BorrowRequest.Status.DECLINED
                if note:
                    req_obj.owner_response_note = note
                req_obj.save()
                messages.info(
                    request,
                    f"Declined {req_obj.requester.username}'s request.",
                )

        elif action == "return":
            if req_obj.status != BorrowRequest.Status.APPROVED:
                messages.warning(
                    request, "Only approved requests can be marked as returned."
                )
            else:
                if book.available_copies < book.total_copies:
                    book.available_copies += 1
                if book.available_copies > 0:
                    book.availability_status = Book.AvailabilityStatus.AVAILABLE
                book.save()
                req_obj.status = BorrowRequest.Status.RETURNED
                if note:
                    req_obj.owner_response_note = note
                req_obj.save()
                messages.success(
                    request,
                    f"Marked '{book.title}' as returned. Copy availability updated.",
                )

    return redirect("requests:inbox")


@login_required
@require_POST
def cancel_request_view(request, pk):
    """Allow the requester to cancel their own pending inquiry."""
    borrow_request = get_object_or_404(BorrowRequest, pk=pk)
    if borrow_request.requester_id != request.user.id:
        raise PermissionDenied("Only the requester can cancel this inquiry.")

    if borrow_request.status == BorrowRequest.Status.PENDING:
        borrow_request.status = BorrowRequest.Status.CANCELLED
        borrow_request.save()
        messages.info(request, "Your inquiry has been cancelled.")
    else:
        messages.warning(request, "Only pending inquiries can be cancelled.")

    return redirect("requests:inbox")
