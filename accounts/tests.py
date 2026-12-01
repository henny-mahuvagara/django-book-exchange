"""Automated tests for accounts authentication, profiles, and avatar validation."""

import io
import shutil
import tempfile

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from .models import UserProfile

User = get_user_model()
TEMP_MEDIA_ROOT = tempfile.mkdtemp()


def _create_test_image(fmt="PNG", size=(64, 64), name="avatar.png"):
    buffer = io.BytesIO()
    img = Image.new("RGB", size, color=(20, 108, 83))
    img.save(buffer, format=fmt)
    buffer.seek(0)
    content_type = "image/png" if fmt == "PNG" else "image/jpeg"
    return SimpleUploadedFile(name, buffer.read(), content_type=content_type)


@override_settings(MEDIA_ROOT=TEMP_MEDIA_ROOT)
class AccountsAndAvatarTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(TEMP_MEDIA_ROOT, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.user = User.objects.create_user(
            username="resident1",
            email="resident1@uni.edu",
            password="StrongPass123!",
            first_name="Aarav",
            last_name="Mehta",
        )

    def test_profile_created_automatically_and_uses_default_avatar(self):
        profile = UserProfile.objects.get(user=self.user)
        self.assertIn("default-avatar.svg", profile.avatar_url)

    def test_user_registration_creates_user_and_profile(self):
        response = self.client.post(
            reverse("accounts:register"),
            data={
                "username": "new_scholar",
                "first_name": "Priya",
                "last_name": "Nair",
                "email": "priya@uni.edu",
                "program": "msc",
                "department": "Computer Science",
                "hall_or_block": "Turing Block A",
                "password1": "ComplexPass#2026",
                "password2": "ComplexPass#2026",
            },
        )
        self.assertRedirects(response, reverse("accounts:profile"))
        created_user = User.objects.get(username="new_scholar")
        self.assertEqual(created_user.profile.department, "Computer Science")
        self.assertEqual(created_user.profile.hall_or_block, "Turing Block A")

    def test_duplicate_email_registration_rejected(self):
        response = self.client.post(
            reverse("accounts:register"),
            data={
                "username": "another_user",
                "first_name": "Test",
                "last_name": "User",
                "email": "RESIDENT1@uni.edu",
                "program": "msc",
                "department": "Physics",
                "hall_or_block": "Block C",
                "password1": "ComplexPass#2026",
                "password2": "ComplexPass#2026",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "already registered")

    def test_login_and_logout_flow(self):
        login_resp = self.client.post(
            reverse("accounts:login"),
            data={"username": "resident1", "password": "StrongPass123!"},
        )
        self.assertRedirects(login_resp, reverse("books:book_list"))
        logout_resp = self.client.post(reverse("accounts:logout"))
        self.assertRedirects(logout_resp, reverse("home"))

    def test_profile_requires_authentication(self):
        resp = self.client.get(reverse("accounts:profile"))
        self.assertEqual(resp.status_code, 302)
        self.assertIn(reverse("accounts:login"), resp.url)

    def test_valid_png_avatar_upload_succeeds(self):
        self.client.force_login(self.user)
        avatar = _create_test_image(fmt="PNG", name="me.png")
        response = self.client.post(
            reverse("accounts:profile_edit"),
            data={
                "first_name": "Aarav",
                "last_name": "Mehta",
                "email": "resident1@uni.edu",
                "program": "mtech",
                "department": "Data Science",
                "hall_or_block": "Block B",
                "avatar": avatar,
            },
        )
        self.assertRedirects(response, reverse("accounts:profile"))
        self.user.profile.refresh_from_db()
        self.assertTrue(bool(self.user.profile.avatar))
        self.assertIn("avatars/user_", self.user.profile.avatar.name)

    def test_invalid_avatar_extension_and_spoofed_file_rejected(self):
        self.client.force_login(self.user)
        # 1. Spoofed plain-text file with .jpg extension
        spoofed = SimpleUploadedFile(
            "fake.jpg",
            b"this is plain text not an image",
            content_type="image/jpeg",
        )
        response = self.client.post(
            reverse("accounts:profile_edit"),
            data={
                "first_name": "Aarav",
                "last_name": "Mehta",
                "email": "resident1@uni.edu",
                "program": "msc",
                "avatar": spoofed,
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("avatar", response.context["profile_form"].errors)

        # 2. Valid GIF image rejected because only JPG/JPEG/PNG are allowed
        gif_buf = io.BytesIO()
        Image.new("RGB", (32, 32), color=(10, 20, 30)).save(gif_buf, format="GIF")
        gif_buf.seek(0)
        gif_file = SimpleUploadedFile("anim.gif", gif_buf.read(), content_type="image/gif")
        gif_resp = self.client.post(
            reverse("accounts:profile_edit"),
            data={
                "first_name": "Aarav",
                "last_name": "Mehta",
                "email": "resident1@uni.edu",
                "program": "msc",
                "avatar": gif_file,
            },
        )
        self.assertEqual(gif_resp.status_code, 200)
        self.assertContains(gif_resp, "Unsupported image format")

    def test_oversized_avatar_rejected(self):
        import os

        self.client.force_login(self.user)
        # Build a genuine PNG image larger than 2 MB using high-entropy pixels
        raw_pixels = os.urandom(950 * 950 * 3)
        img = Image.frombytes("RGB", (950, 950), raw_pixels)
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        self.assertGreater(buf.tell(), 2 * 1024 * 1024)
        buf.seek(0)
        oversized = SimpleUploadedFile(
            "huge.png",
            buf.read(),
            content_type="image/png",
        )
        response = self.client.post(
            reverse("accounts:profile_edit"),
            data={
                "first_name": "Aarav",
                "last_name": "Mehta",
                "email": "resident1@uni.edu",
                "program": "msc",
                "avatar": oversized,
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "must not exceed 2 MB")
