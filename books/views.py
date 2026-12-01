"""Views for homepage, catalog browsing, pagination, and book CRUD."""

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render

from requests.forms import BorrowRequestForm
from requests.models import BorrowRequest

from .forms import BookFilterForm, BookForm
from .models import Book

User = get_user_model()

BOOKS_PER_PAGE = 6


def _paginate_queryset(request, queryset, per_page=BOOKS_PER_PAGE):
    """Paginate queryset safely, handling invalid and out-of-range page numbers."""
    paginator = Paginator(queryset, per_page)
    raw_page = request.GET.get("page", "1")
    try:
        page_obj = paginator.page(raw_page)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        try:
            if int(raw_page) < 1:
                page_obj = paginator.page(1)
            else:
                page_obj = paginator.page(paginator.num_pages)
        except (TypeError, ValueError):
            page_obj = paginator.page(1)

    query_params = request.GET.copy()
    query_params.pop("page", None)
    base_query = query_params.urlencode()
    return paginator, page_obj, base_query


def home_view(request):
    """Public-facing homepage with platform overview and featured academic listings."""
    featured_books = (
        Book.objects.select_related("owner", "owner__profile")
        .filter(availability_status=Book.AvailabilityStatus.AVAILABLE)
        .order_by("-created_at")[:6]
    )
    if not featured_books:
        featured_books = Book.objects.select_related("owner", "owner__profile").order_by(
            "-created_at"
        )[:6]

    subject_breakdown = (
        Book.objects.values("subject")
        .annotate(total=Count("id"))
        .order_by("-total")[:6]
    )
    subject_labels = dict(Book.Subject.choices)
    for item in subject_breakdown:
        item["label"] = subject_labels.get(item["subject"], item["subject"])

    stats = {
        "total_books": Book.objects.count(),
        "available_books": Book.objects.filter(
            availability_status=Book.AvailabilityStatus.AVAILABLE
        ).count(),
        "total_residents": User.objects.filter(is_active=True).count(),
        "fulfilled_requests": BorrowRequest.objects.filter(
            status__in=[
                BorrowRequest.Status.APPROVED,
                BorrowRequest.Status.RETURNED,
            ]
        ).count(),
    }

    return render(
        request,
        "home.html",
        {
            "featured_books": featured_books,
            "subject_breakdown": subject_breakdown,
            "stats": stats,
        },
    )


def book_list_view(request):
    """Browse, search, filter, and paginate academic book listings."""
    filter_form = BookFilterForm(request.GET)
    books_qs = Book.objects.select_related("owner", "owner__profile").all()

    q = ""
    subject = ""
    availability = ""
    listing_type = ""
    sort = "newest"

    if filter_form.is_valid():
        q = filter_form.cleaned_data.get("q", "").strip()
        subject = filter_form.cleaned_data.get("subject", "")
        availability = filter_form.cleaned_data.get("availability", "")
        listing_type = filter_form.cleaned_data.get("listing_type", "")
        sort = filter_form.cleaned_data.get("sort") or "newest"

    if q:
        normalized_q = q.replace("-", "").replace(" ", "")
        books_qs = books_qs.filter(
            Q(title__icontains=q)
            | Q(author__icontains=q)
            | Q(isbn__icontains=normalized_q)
            | Q(description__icontains=q)
            | Q(publisher__icontains=q)
        )

    if subject:
        books_qs = books_qs.filter(subject=subject)

    if availability:
        books_qs = books_qs.filter(availability_status=availability)

    if listing_type:
        books_qs = books_qs.filter(listing_type=listing_type)

    sort_map = {
        "newest": "-created_at",
        "title_asc": "title",
        "edition_desc": "-edition",
        "available_first": "-available_copies",
    }
    books_qs = books_qs.order_by(sort_map.get(sort, "-created_at"), "-created_at")

    paginator, page_obj, base_query = _paginate_queryset(request, books_qs)

    context = {
        "filter_form": filter_form,
        "page_obj": page_obj,
        "paginator": paginator,
        "base_query": base_query,
        "total_results": paginator.count,
        "has_active_filters": any([q, subject, availability, listing_type]),
    }
    return render(request, "books/book_list.html", context)


def book_detail_view(request, pk):
    """Show complete details for a single book plus borrowing/exchange inquiry form."""
    book = get_object_or_404(
        Book.objects.select_related("owner", "owner__profile"),
        pk=pk,
    )
    is_owner = request.user.is_authenticated and book.owner_id == request.user.id

    existing_request = None
    inquiry_form = None
    if request.user.is_authenticated and not is_owner:
        existing_request = (
            BorrowRequest.objects.filter(
                book=book,
                requester=request.user,
                status__in=[
                    BorrowRequest.Status.PENDING,
                    BorrowRequest.Status.APPROVED,
                ],
            )
            .order_by("-created_at")
            .first()
        )
        inquiry_form = BorrowRequestForm(book=book, requester=request.user)

    related_books = (
        Book.objects.select_related("owner")
        .filter(subject=book.subject)
        .exclude(pk=book.pk)
        .order_by("-created_at")[:3]
    )

    return render(
        request,
        "books/book_detail.html",
        {
            "book": book,
            "is_owner": is_owner,
            "existing_request": existing_request,
            "inquiry_form": inquiry_form,
            "related_books": related_books,
        },
    )


@login_required
def my_books_view(request):
    """Management dashboard for the current resident's listed books."""
    queryset = Book.objects.filter(owner=request.user).order_by("-created_at")
    paginator, page_obj, base_query = _paginate_queryset(
        request, queryset, per_page=8
    )

    return render(
        request,
        "books/my_books.html",
        {
            "page_obj": page_obj,
            "paginator": paginator,
            "base_query": base_query,
            "total_books": paginator.count,
            "available_count": queryset.filter(
                availability_status=Book.AvailabilityStatus.AVAILABLE
            ).count(),
            "lent_count": queryset.filter(
                availability_status=Book.AvailabilityStatus.LENT_OUT
            ).count(),
        },
    )


@login_required
def book_create_view(request):
    """Create a new academic book listing owned by the authenticated user."""
    if request.method == "POST":
        form = BookForm(request.POST, request.FILES)
        if form.is_valid():
            book = form.save(commit=False)
            book.owner = request.user
            book.save()
            messages.success(
                request,
                f"Listing '{book.title}' has been added to the catalog.",
            )
            return redirect("books:book_detail", pk=book.pk)
    else:
        form = BookForm()

    return render(
        request,
        "books/book_form.html",
        {
            "form": form,
            "is_edit": False,
            "page_title": "List an Academic Resource",
        },
    )


@login_required
def book_update_view(request, pk):
    """Edit an existing book listing; restricted strictly to its owner."""
    book = get_object_or_404(Book, pk=pk)
    if book.owner_id != request.user.id:
        raise PermissionDenied("You do not have permission to edit this book listing.")

    old_cover = book.cover_image.name if book.cover_image else None

    if request.method == "POST":
        form = BookForm(request.POST, request.FILES, instance=book)
        if form.is_valid():
            updated_book = form.save(commit=False)
            if form.cleaned_data.get("remove_cover") and not request.FILES.get(
                "cover_image"
            ):
                if updated_book.cover_image:
                    updated_book.cover_image.delete(save=False)
                updated_book.cover_image = None
            elif request.FILES.get("cover_image") and old_cover:
                book.cover_image.storage.delete(old_cover)

            updated_book.save()
            messages.success(
                request,
                f"Updated listing details for '{updated_book.title}'.",
            )
            return redirect("books:book_detail", pk=updated_book.pk)
    else:
        form = BookForm(instance=book)

    return render(
        request,
        "books/book_form.html",
        {
            "form": form,
            "book": book,
            "is_edit": True,
            "page_title": f"Edit: {book.title}",
        },
    )


@login_required
def book_delete_view(request, pk):
    """Confirm and delete a book listing; restricted strictly to its owner."""
    book = get_object_or_404(Book, pk=pk)
    if book.owner_id != request.user.id:
        raise PermissionDenied(
            "You do not have permission to delete this book listing."
        )

    if request.method == "POST":
        title = book.title
        if book.cover_image:
            book.cover_image.delete(save=False)
        book.delete()
        messages.success(request, f"Listing '{title}' has been deleted.")
        return redirect("books:my_books")

    return render(
        request,
        "books/book_confirm_delete.html",
        {"book": book},
    )
