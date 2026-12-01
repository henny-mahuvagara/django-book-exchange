"""Automated tests for borrowing & exchange inquiries and ownership permissions."""

from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from books.models import Book

from .models import BorrowRequest

User = get_user_model()


class BorrowRequestWorkflowTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            username="lender",
            email="lender@uni.edu",
            password="Password123!",
        )
        self.borrower = User.objects.create_user(
            username="borrower",
            email="borrower@uni.edu",
            password="Password123!",
        )
        self.intruder = User.objects.create_user(
            username="intruder",
            email="intruder@uni.edu",
            password="Password123!",
        )
        self.book = Book.objects.create(
            owner=self.owner,
            title="Deep Learning",
            author="Ian Goodfellow",
            isbn="9780262035613",
            edition=1,
            subject=Book.Subject.COMPUTER_SCIENCE,
            listing_type=Book.ListingType.BOTH,
            total_copies=1,
            available_copies=1,
            availability_status=Book.AvailabilityStatus.AVAILABLE,
            description="Graduate reference text on neural networks and optimization.",
        )

    def test_owner_cannot_request_own_book(self):
        self.client.force_login(self.owner)
        resp = self.client.post(
            reverse("requests:create_request", kwargs={"book_pk": self.book.pk}),
            data={
                "request_type": BorrowRequest.RequestType.BORROW,
                "duration_days": 14,
                "preferred_pickup_date": (timezone.localdate() + timedelta(days=1)).isoformat(),
                "message": "Trying to request my own listing.",
            },
        )
        self.assertEqual(resp.status_code, 403)

    def test_exchange_request_requires_proposed_book(self):
        self.client.force_login(self.borrower)
        resp = self.client.post(
            reverse("requests:create_request", kwargs={"book_pk": self.book.pk}),
            data={
                "request_type": BorrowRequest.RequestType.EXCHANGE,
                "duration_days": 21,
                "preferred_pickup_date": (timezone.localdate() + timedelta(days=2)).isoformat(),
                "proposed_exchange_book": "",
                "message": "Would love to swap for a month.",
            },
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Please name the book you offer for exchange.")
        self.assertEqual(BorrowRequest.objects.count(), 0)

    def test_borrow_inquiry_approve_and_return_updates_copies_atomically(self):
        self.client.force_login(self.borrower)
        pickup = (timezone.localdate() + timedelta(days=2)).isoformat()
        create_resp = self.client.post(
            reverse("requests:create_request", kwargs={"book_pk": self.book.pk}),
            data={
                "request_type": BorrowRequest.RequestType.BORROW,
                "duration_days": 14,
                "preferred_pickup_date": pickup,
                "message": "Preparing for CS601 seminar exam, can collect at 6 PM.",
            },
        )
        self.assertRedirects(create_resp, reverse("requests:inbox"))
        req_obj = BorrowRequest.objects.get()

        # Non-owner cannot approve
        self.client.force_login(self.intruder)
        intruder_resp = self.client.post(
            reverse("requests:respond_request", kwargs={"pk": req_obj.pk}),
            data={"action": "approve"},
        )
        self.assertEqual(intruder_resp.status_code, 403)

        # Owner approves -> available_copies drops to 0 and status becomes lent_out
        self.client.force_login(self.owner)
        approve_resp = self.client.post(
            reverse("requests:respond_request", kwargs={"pk": req_obj.pk}),
            data={"action": "approve", "owner_response_note": "Meet at Block A lobby."},
        )
        self.assertRedirects(approve_resp, reverse("requests:inbox"))
        self.book.refresh_from_db()
        req_obj.refresh_from_db()
        self.assertEqual(req_obj.status, BorrowRequest.Status.APPROVED)
        self.assertEqual(self.book.available_copies, 0)
        self.assertEqual(self.book.availability_status, Book.AvailabilityStatus.LENT_OUT)

        # Owner marks returned -> available_copies restored to 1 and status becomes available
        return_resp = self.client.post(
            reverse("requests:respond_request", kwargs={"pk": req_obj.pk}),
            data={"action": "return"},
        )
        self.assertRedirects(return_resp, reverse("requests:inbox"))
        self.book.refresh_from_db()
        req_obj.refresh_from_db()
        self.assertEqual(req_obj.status, BorrowRequest.Status.RETURNED)
        self.assertEqual(self.book.available_copies, 1)
        self.assertEqual(self.book.availability_status, Book.AvailabilityStatus.AVAILABLE)

    def test_requester_can_cancel_pending_inquiry(self):
        req_obj = BorrowRequest.objects.create(
            book=self.book,
            requester=self.borrower,
            request_type=BorrowRequest.RequestType.BORROW,
            duration_days=7,
            preferred_pickup_date=timezone.localdate() + timedelta(days=1),
            message="Need this book for a short weekend reading.",
        )
        self.client.force_login(self.borrower)
        resp = self.client.post(
            reverse("requests:cancel_request", kwargs={"pk": req_obj.pk})
        )
        self.assertRedirects(resp, reverse("requests:inbox"))
        req_obj.refresh_from_db()
        self.assertEqual(req_obj.status, BorrowRequest.Status.CANCELLED)
