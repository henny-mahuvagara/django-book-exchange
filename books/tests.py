"""Automated tests for books CRUD, validation, ownership, and pagination."""

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from .models import Book
from .validators import validate_isbn

User = get_user_model()


class BookValidationAndCRUDTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            username="owner_user",
            email="owner@uni.edu",
            password="Password123!",
        )
        self.other_user = User.objects.create_user(
            username="other_user",
            email="other@uni.edu",
            password="Password123!",
        )
        self.book = Book.objects.create(
            owner=self.owner,
            title="Introduction to Algorithms",
            author="Thomas H. Cormen",
            isbn="9780262033848",
            edition=3,
            subject=Book.Subject.COMPUTER_SCIENCE,
            total_copies=2,
            available_copies=2,
            availability_status=Book.AvailabilityStatus.AVAILABLE,
            description="Classic graduate textbook on algorithms and data structures.",
        )

    def test_isbn_10_and_isbn_13_validation(self):
        # Valid ISBN-10 (including trailing X) and ISBN-13
        validate_isbn("0-262-03384-4")
        validate_isbn("0-306-40615-2")
        validate_isbn("0-439-42089-X")
        validate_isbn("978-0-262-03384-8")

        with self.assertRaises(ValidationError):
            validate_isbn("978-0-262-03384-9")  # bad check digit
        with self.assertRaises(ValidationError):
            validate_isbn("12345")  # wrong length

    def test_model_validation_rejects_inconsistent_copy_counts(self):
        invalid_book = Book(
            owner=self.owner,
            title="Operating Systems",
            author="Silberschatz",
            isbn="9781119800361",
            edition=10,
            total_copies=1,
            available_copies=3,
            availability_status=Book.AvailabilityStatus.AVAILABLE,
            description="Comprehensive operating systems textbook.",
        )
        with self.assertRaises(ValidationError):
            invalid_book.full_clean()

    def test_authenticated_user_can_create_book_listing(self):
        self.client.force_login(self.owner)
        response = self.client.post(
            reverse("books:book_create"),
            data={
                "title": "Pattern Recognition and Machine Learning",
                "author": "Christopher M. Bishop",
                "isbn": "978-0-387-31073-2",
                "edition": 1,
                "publisher": "Springer",
                "publication_year": 2006,
                "subject": Book.Subject.COMPUTER_SCIENCE,
                "resource_type": Book.ResourceType.TEXTBOOK,
                "condition": Book.Condition.GOOD,
                "listing_type": Book.ListingType.BOTH,
                "total_copies": 1,
                "available_copies": 1,
                "availability_status": Book.AvailabilityStatus.AVAILABLE,
                "pickup_location": "Block A Study Room",
                "description": "Clean copy covering Bayesian methods and graphical models.",
            },
        )
        self.assertEqual(Book.objects.count(), 2)
        created = Book.objects.get(isbn="9780387310732")
        self.assertRedirects(response, created.get_absolute_url())

    def test_anonymous_user_redirected_from_create_and_edit(self):
        resp_create = self.client.get(reverse("books:book_create"))
        self.assertEqual(resp_create.status_code, 302)

        resp_edit = self.client.get(
            reverse("books:book_update", kwargs={"pk": self.book.pk})
        )
        self.assertEqual(resp_edit.status_code, 302)

    def test_non_owner_blocked_from_editing_or_deleting(self):
        self.client.force_login(self.other_user)
        edit_resp = self.client.get(
            reverse("books:book_update", kwargs={"pk": self.book.pk})
        )
        self.assertEqual(edit_resp.status_code, 403)

        del_resp = self.client.post(
            reverse("books:book_delete", kwargs={"pk": self.book.pk})
        )
        self.assertEqual(del_resp.status_code, 403)
        self.assertTrue(Book.objects.filter(pk=self.book.pk).exists())

    def test_owner_can_update_and_delete_book(self):
        self.client.force_login(self.owner)
        update_resp = self.client.post(
            reverse("books:book_update", kwargs={"pk": self.book.pk}),
            data={
                "title": "Introduction to Algorithms (Updated)",
                "author": "Thomas H. Cormen",
                "isbn": "978-0-262-03384-8",
                "edition": 4,
                "subject": Book.Subject.COMPUTER_SCIENCE,
                "resource_type": Book.ResourceType.TEXTBOOK,
                "condition": Book.Condition.LIKE_NEW,
                "listing_type": Book.ListingType.LEND,
                "total_copies": 2,
                "available_copies": 1,
                "availability_status": Book.AvailabilityStatus.AVAILABLE,
                "description": "Fourth edition with revised dynamic programming chapters.",
            },
        )
        self.assertRedirects(update_resp, self.book.get_absolute_url())
        self.book.refresh_from_db()
        self.assertEqual(self.book.edition, 4)

        del_resp = self.client.post(
            reverse("books:book_delete", kwargs={"pk": self.book.pk})
        )
        self.assertRedirects(del_resp, reverse("books:my_books"))
        self.assertFalse(Book.objects.filter(pk=self.book.pk).exists())


class BookPaginationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="paginator_user",
            email="pag@uni.edu",
            password="Password123!",
        )
        for i in range(1, 15):
            Book.objects.create(
                owner=self.user,
                title=f"Graduate Systems Volume {i:02d}",
                author=f"Author {i}",
                isbn="9780262033848",
                edition=1,
                subject=(
                    Book.Subject.COMPUTER_SCIENCE
                    if i <= 10
                    else Book.Subject.MATHEMATICS
                ),
                total_copies=1,
                available_copies=1,
                availability_status=Book.AvailabilityStatus.AVAILABLE,
                description="Detailed graduate academic resource for catalog pagination.",
            )

    def test_pagination_splits_pages_and_handles_edge_cases(self):
        # 14 books with 6 per page -> 3 pages (6, 6, 2)
        resp_p1 = self.client.get(reverse("books:book_list"))
        self.assertEqual(resp_p1.status_code, 200)
        self.assertEqual(len(resp_p1.context["page_obj"]), 6)
        self.assertEqual(resp_p1.context["paginator"].num_pages, 3)

        resp_p3 = self.client.get(reverse("books:book_list") + "?page=3")
        self.assertEqual(len(resp_p3.context["page_obj"]), 2)

        # Invalid & out-of-range page numbers degrade safely
        resp_invalid = self.client.get(reverse("books:book_list") + "?page=abc")
        self.assertEqual(resp_invalid.status_code, 200)
        self.assertEqual(resp_invalid.context["page_obj"].number, 1)

        resp_high = self.client.get(reverse("books:book_list") + "?page=999")
        self.assertEqual(resp_high.status_code, 200)
        self.assertEqual(resp_high.context["page_obj"].number, 3)

        resp_neg = self.client.get(reverse("books:book_list") + "?page=-4")
        self.assertEqual(resp_neg.status_code, 200)
        self.assertEqual(resp_neg.context["page_obj"].number, 1)

    def test_pagination_preserves_search_and_subject_filters(self):
        resp = self.client.get(
            reverse("books:book_list") + "?subject=computer_science&page=1"
        )
        self.assertEqual(resp.context["paginator"].count, 10)
        self.assertIn("subject=computer_science", resp.context["base_query"])
        self.assertContains(resp, "subject=computer_science&amp;page=2")

    def test_homepage_and_404_render_cleanly(self):
        home_resp = self.client.get(reverse("home"))
        self.assertEqual(home_resp.status_code, 200)
        self.assertContains(home_resp, "ScholarShelf")

        not_found_resp = self.client.get("/books/999999/")
        self.assertEqual(not_found_resp.status_code, 404)

        resident_resp = self.client.get(
            reverse("accounts:resident_profile", kwargs={"username": "paginator_user"})
        )
        self.assertEqual(resident_resp.status_code, 200)
