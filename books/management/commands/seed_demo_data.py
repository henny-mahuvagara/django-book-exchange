"""Populate sample postgraduate residents and academic books for demonstration."""

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from books.models import Book

User = get_user_model()

SAMPLE_BOOKS = [
    ("Introduction to Algorithms", "Thomas H. Cormen, Charles E. Leiserson", "9780262033848", 3, "MIT Press", 2009, Book.Subject.COMPUTER_SCIENCE, Book.ResourceType.TEXTBOOK),
    ("Deep Learning", "Ian Goodfellow, Yoshua Bengio, Aaron Courville", "9780262035613", 1, "MIT Press", 2016, Book.Subject.COMPUTER_SCIENCE, Book.ResourceType.TEXTBOOK),
    ("Pattern Recognition and Machine Learning", "Christopher M. Bishop", "9780387310732", 1, "Springer", 2006, Book.Subject.COMPUTER_SCIENCE, Book.ResourceType.TEXTBOOK),
    ("Designing Data-Intensive Applications", "Martin Kleppmann", "9781449373320", 1, "O'Reilly Media", 2017, Book.Subject.COMPUTER_SCIENCE, Book.ResourceType.REFERENCE),
    ("Linear Algebra Done Right", "Sheldon Axler", "9783319110790", 3, "Springer", 2015, Book.Subject.MATHEMATICS, Book.ResourceType.TEXTBOOK),
    ("Convex Optimization", "Stephen Boyd, Lieven Vandenberghe", "9780521833783", 1, "Cambridge University Press", 2004, Book.Subject.MATHEMATICS, Book.ResourceType.TEXTBOOK),
    ("Operating System Concepts", "Abraham Silberschatz, Greg Gagne", "9781119800361", 10, "Wiley", 2018, Book.Subject.COMPUTER_SCIENCE, Book.ResourceType.TEXTBOOK),
    ("Computer Architecture: A Quantitative Approach", "John L. Hennessy, David A. Patterson", "9780128119051", 6, "Morgan Kaufmann", 2017, Book.Subject.ENGINEERING, Book.ResourceType.TEXTBOOK),
    ("Principles of Mathematical Analysis", "Walter Rudin", "9780070542358", 3, "McGraw-Hill", 1976, Book.Subject.MATHEMATICS, Book.ResourceType.TEXTBOOK),
    ("Introduction to Quantum Mechanics", "David J. Griffiths", "9781107189638", 3, "Cambridge University Press", 2018, Book.Subject.PHYSICS, Book.ResourceType.TEXTBOOK),
    ("Microeconomic Theory", "Andreu Mas-Colell, Michael D. Whinston", "9780195073409", 1, "Oxford University Press", 1995, Book.Subject.ECONOMICS, Book.ResourceType.TEXTBOOK),
    ("GATE & Qualifying CS Comprehensive Manual", "Academic Review Collective", "9780262033848", 2, "Campus Press", 2024, Book.Subject.EXAM_PREP, Book.ResourceType.EXAM_GUIDE),
]


class Command(BaseCommand):
    help = "Seed sample postgraduate residents and 12 academic book listings."

    def handle(self, *args, **options):
        residents = [
            ("ananya_cs", "Ananya", "Sharma", "ananya@campus.edu", "msc", "Computer Science", "Turing Block A"),
            ("rohan_math", "Rohan", "Verma", "rohan@campus.edu", "phd", "Mathematics", "Euler Block C"),
        ]
        created_users = []
        for username, first, last, email, prog, dept, block in residents:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={"first_name": first, "last_name": last, "email": email},
            )
            if created:
                user.set_password("ScholarDemo#2026")
                user.save()
            profile = user.profile
            profile.program = prog
            profile.department = dept
            profile.hall_or_block = block
            profile.save()
            created_users.append(user)

        created_count = 0
        for idx, item in enumerate(SAMPLE_BOOKS):
            title, author, isbn, edition, pub, year, subj, rtype = item
            owner = created_users[idx % len(created_users)]
            _, created = Book.objects.get_or_create(
                title=title,
                owner=owner,
                defaults={
                    "author": author,
                    "isbn": isbn,
                    "edition": edition,
                    "publisher": pub,
                    "publication_year": year,
                    "subject": subj,
                    "resource_type": rtype,
                    "condition": Book.Condition.GOOD,
                    "listing_type": Book.ListingType.BOTH,
                    "total_copies": 2 if idx % 3 == 0 else 1,
                    "available_copies": 2 if idx % 3 == 0 else 1,
                    "availability_status": Book.AvailabilityStatus.AVAILABLE,
                    "pickup_location": f"{owner.profile.hall_or_block} Reading Room",
                    "description": f"Graduate-level study copy of {title} by {author}. Available for peer lending or semester exchange.",
                },
            )
            if created:
                created_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Seed complete: {len(created_users)} demo residents ready, {created_count} new books added."
            )
        )
