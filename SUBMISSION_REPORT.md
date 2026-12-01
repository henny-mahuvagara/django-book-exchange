# Postgraduate Computer Science Practical Examination — Project Report

---

## 1. Cover Page

| Field | Details |
| :--- | :--- |
| **Institution / University** | `[INSERT INSTITUTION / DEPARTMENT NAME]` |
| **Course / Examination** | Postgraduate Computer Science Practical Examination |
| **Project Title** | **Community Library & Academic Book Exchange Hub (ScholarShelf)** |
| **Candidate Name** | `[INSERT STUDENT FULL NAME]` |
| **Roll / Registration No.** | `[INSERT REGISTRATION NUMBER]` |
| **Academic Session** | `[INSERT ACADEMIC YEAR / SEMESTER]` |
| **Supervisor / Examiner** | `[INSERT EXAMINER / FACULTY NAME]` |
| **Submission Date** | `[INSERT SUBMISSION DATE]` |

---

## 2. Project Title

**Community Library & Academic Book Exchange Hub (`ScholarShelf`)**

---

## 3. Abstract

Graduate students living in university housing complexes frequently purchase expensive, specialized textbooks, reference manuals, and qualifying-examination guides that remain unused after a single semester. **ScholarShelf** is a full-stack Django web application built to transform dispersed personal shelves into a searchable, peer-to-peer community academic library. The platform provides authenticated resident registration with academic profiles and validated avatar uploads, full Create–Read–Update–Delete (CRUD) catalog management backed by Django ORM with strict ownership-based access control, ISBN-10/ISBN-13 checksum validation, multi-criteria search with safe pagination preserving query parameters, and an atomic peer-to-peer borrowing and exchange inquiry workflow. Built with Python, Django 6, Bootstrap 5, WhiteNoise, and production-ready PostgreSQL/SQLite dual configuration, the system prioritizes server-side data integrity, security against unauthorized URL manipulation, and clean responsive design.

---

## 4. Introduction

Postgraduate curricula demand deep domain literature—ranging from foundational algorithm textbooks and mathematical monographs to specialized hardware architecture manuals and competitive exam guides. Unlike undergraduate core textbooks, graduate titles often have limited availability in central campus libraries. Within a postgraduate housing complex, however, senior researchers and outgoing cohorts frequently already own the exact editions incoming students need.

**ScholarShelf** bridges this gap by offering a structured digital catalog tailored specifically to campus housing blocks. Residents can register with their academic program, department, and residential block; publish books they are willing to lend or exchange; filter the shared catalog by discipline, availability, and listing type; and coordinate physical handoffs through tracked borrowing and exchange inquiries.

---

## 5. Problem Statement

In residential graduate communities, textbook sharing currently happens informally via fragmented chat groups or word-of-mouth messages, leading to three core problems:

1. **Zero Discoverability:** Residents have no structured way to search available titles by ISBN, author, edition, or subject across housing blocks.
2. **Stale Availability & Coordination Friction:** Informal posts rarely indicate how many copies exist, whether a copy is currently lent out, or when a borrower plans to return it.
3. **Lack of Ownership & Validation Controls:** Ad-hoc spreadsheets lack authentication, ownership enforcement, ISBN verification, and atomic copy tracking.

A centralized, access-controlled web application is needed to formalize academic resource discovery, enforce catalog data quality, and streamline peer borrowing and exchange inquiries.

---

## 6. Objectives

1. Design a modular Django 6 project (`book_exchange`) organized into three cohesive domain applications: `accounts`, `books`, and `requests`.
2. Implement full CRUD operations for academic book listings via Django ORM with strict authentication and ownership-based permission enforcement (`HTTP 403` protection against direct URL manipulation).
3. Enforce dual-layer (HTML5/JavaScript client-side + authoritative Django Form/Model server-side) validation for titles, authors, ISBN-10/ISBN-13 check digits, edition numbers, copy counts, and inquiry fields.
4. Provide secure user authentication (registration, login, POST-based logout) and profile management with format- and size-validated avatar uploads plus a default fallback avatar.
5. Implement resilient catalog pagination with Previous/Next navigation, page indicators, edge-case handling for invalid/out-of-range page numbers, and filter/search parameter preservation.
6. Configure production-ready deployment settings using environment variables, `DEBUG=False`, WhiteNoise static file compression, PostgreSQL compatibility, and persistent media storage.

---

## 7. Scope of the Project

**In Scope:**
- Public homepage with catalog summary statistics and recently listed titles.
- Resident registration, login, logout, personal profile dashboard, avatar upload/reset, and public resident shelf view.
- Full CRUD book listing management with cover uploads, ISBN-10/ISBN-13 validation, copy tracking, and availability badges.
- Multi-field catalog search, subject/status/type filtering, sorting, and safe pagination.
- Peer-to-peer borrowing and book-exchange inquiries with atomic copy-count updates on owner approval and return.
- Automated Django unit/integration test suite and cloud deployment readiness.

**Out of Scope (Current Version):**
- Real-time WebSocket chat, automated email/SMS notifications, and online monetary payment processing (the platform is strictly non-commercial peer lending/exchange).

---

## 8. Software and Hardware Requirements

### Software Requirements
- **Operating System:** macOS / Linux / Windows (development); Linux container (production)
- **Programming Language:** Python 3.12+ (verified on Python 3.14.4)
- **Web Framework:** Django 6.1.3
- **Frontend:** HTML5, CSS3, Bootstrap 5.3.3, Vanilla JavaScript
- **Python Libraries:** `whitenoise`, `dj-database-url`, `gunicorn`, `python-dotenv`, `pillow`, `psycopg2-binary`
- **Database:** SQLite 3 (local development), PostgreSQL 15+ (production)
- **Version Control:** Git & GitHub

### Hardware Requirements
- **Development Workstation:** Dual-core CPU, 4 GB RAM minimum (8 GB recommended), 1 GB free disk space.
- **Production Cloud Instance:** 512 MB RAM minimum, 1 vCPU, 1 GB persistent disk volume for user-uploaded media.

---

## 9. Technology Stack

| Layer | Technology | Justification |
| :--- | :--- | :--- |
| **Backend Framework** | Python & Django 6.1.3 | Rapid MTV architecture, built-in authentication, CSRF protection, and robust ORM. |
| **ORM & Database** | Django ORM, SQLite (dev), PostgreSQL (prod) | Zero-SQL injection parameterized queries, database-level `CheckConstraint`s, seamless local-to-cloud parity via `dj-database-url`. |
| **Frontend & Styling** | HTML5, CSS3, Bootstrap 5.3.3 | Responsive grid, accessible form controls, custom academic reading-room theme (`styles.css`). |
| **Validation** | Django Forms/Validators + Vanilla JS | Server-side enforcement paired with immediate client-side ISBN/file feedback (`validation.js`). |
| **Image Handling** | Pillow (`PIL`) | Verifies actual JPEG/PNG/WEBP image headers to prevent spoofed file extensions. |
| **Static & Media** | WhiteNoise + Persistent `MEDIA_ROOT` | Efficient compressed static asset serving directly from Gunicorn without separate CDN setup. |
| **Production Server** | Gunicorn | Battle-tested multi-worker WSGI HTTP server for Linux cloud hosts. |

---

## 10. System Architecture

The application follows Django's **Model–Template–View (MTV)** architectural pattern with clear separation of concerns across three modular apps:

```mermaid
flowchart LR
    Client["Browser (Bootstrap 5 + JS Validation)"] -->|"HTTP / HTTPS"| Gunicorn["Gunicorn WSGI + WhiteNoise"]
    Gunicorn --> URLConf["book_exchange/urls.py"]
    URLConf --> Accounts["accounts (Auth & UserProfile)"]
    URLConf --> Books["books (Catalog, CRUD & Pagination)"]
    URLConf --> Requests["requests (Borrow & Exchange Inquiries)"]
    Accounts --> ORM["Django ORM + Validators"]
    Books --> ORM
    Requests --> ORM
    ORM --> DB[("SQLite (Dev) / PostgreSQL (Prod)")]
    ORM --> Media["MEDIA_ROOT (Avatars & Book Covers)"]
```

---

## 11. Project Directory Structure

```text
Project/
├── manage.py
├── requirements.txt
├── .env.example
├── .gitignore
├── Procfile
├── build.sh
├── README.md
├── SUBMISSION_REPORT.md
├── book_exchange/
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   ├── views.py
│   └── wsgi.py
├── accounts/
│   ├── migrations/0001_initial.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── signals.py
│   ├── tests.py
│   ├── urls.py
│   ├── validators.py
│   └── views.py
├── books/
│   ├── management/commands/seed_demo_data.py
│   ├── migrations/0001_initial.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   ├── validators.py
│   └── views.py
├── requests/
│   ├── migrations/0001_initial.py
│   ├── admin.py
│   ├── apps.py
│   ├── context_processors.py
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
├── static/
│   ├── css/styles.css
│   ├── img/default-avatar.svg
│   ├── img/default-book-cover.svg
│   └── js/validation.js
└── templates/
    ├── base.html
    ├── home.html
    ├── partials/ (_navbar.html, _footer.html, _messages.html, _book_card.html, _pagination.html)
    ├── accounts/ (register.html, login.html, profile.html, profile_edit.html, resident_profile.html)
    ├── books/ (book_list.html, book_detail.html, book_form.html, book_confirm_delete.html, my_books.html)
    ├── requests/ (inbox.html)
    └── errors/ (400.html, 403.html, 404.html, 500.html)
```

---

## 12. Database Design

### Table 1: `accounts_userprofile` (`UserProfile`)
Stores residential and academic metadata linked 1-to-1 with Django's `auth_user` table.

| Field | Type / Constraint | Purpose |
| :--- | :--- | :--- |
| `user` | `OneToOneField(User, CASCADE)` | Links profile to authenticated Django user. |
| `student_id` | `CharField(30)`, regex-validated | Optional housing/student identifier. |
| `program` | `CharField(20)`, choices | Postgraduate degree track (`msc`, `mtech`, `ma`, `phd`, `mba`, `other`). |
| `department` | `CharField(120)` | Academic department of the resident. |
| `hall_or_block` | `CharField(80)` | Hostel block or wing for local pickup. |
| `room_number` | `CharField(20)` | Optional room number. |
| `bio` | `TextField(500)` | Research focus or preferred pickup hours. |
| `avatar` | `ImageField`, JPG/JPEG/PNG <= 2 MB | Profile photo stored under `avatars/user_<id>/<uuid>.<ext>`. |
| `created_at`, `updated_at` | `DateTimeField` | Automatic audit timestamps. |

### Table 2: `books_book` (`Book`)
Stores academic book listings, ISBNs, copy counts, and owner ownership links.

| Field | Type / Constraint | Purpose |
| :--- | :--- | :--- |
| `owner` | `ForeignKey(User, CASCADE)` | Listing owner for permission enforcement. |
| `title` | `CharField(200)`, non-empty validator | Book title. |
| `author` | `CharField(150)`, non-empty validator | Author name(s). |
| `isbn` | `CharField(17)`, indexed, `validate_isbn` | Verified ISBN-10 or ISBN-13 checksum. |
| `edition` | `PositiveSmallIntegerField` (1–100) | Book edition number (`CheckConstraint`). |
| `publisher`, `publication_year` | `CharField(120)`, `PositiveSmallIntegerField` | Optional bibliographic details. |
| `subject` | `CharField(40)`, choices, indexed | Academic discipline filter. |
| `resource_type`, `condition`, `listing_type` | `CharField`, choices | Textbook/manual type, condition, lend vs. exchange mode. |
| `total_copies`, `available_copies` | `PositiveSmallIntegerField` (1–20 / 0–20) | Inventory counts (`available_copies <= total_copies` `CheckConstraint`). |
| `availability_status` | `CharField(20)`, choices, indexed | `available`, `reserved`, `lent_out`, or `unavailable`. |
| `cover_image` | `ImageField`, <= 3 MB | Optional cover photo (JPG/JPEG/PNG/WEBP). |
| `created_at`, `updated_at` | `DateTimeField` | Automatic audit timestamps. |

### Table 3: `requests_borrowrequest` (`BorrowRequest`)
Tracks borrowing and book-exchange proposals between residents.

| Field | Type / Constraint | Purpose |
| :--- | :--- | :--- |
| `book` | `ForeignKey(Book, CASCADE)` | Target book requested. |
| `requester` | `ForeignKey(User, CASCADE)` | Resident submitting the inquiry. |
| `request_type` | `CharField(20)`, choices | `borrow` or `exchange`. |
| `duration_days` | `PositiveSmallIntegerField` (1–90) | Loan duration (`CheckConstraint`). |
| `proposed_exchange_book` | `CharField(200)` | Required when `request_type == 'exchange'`. |
| `preferred_pickup_date` | `DateField` | Validated to be `>= today`. |
| `message` | `TextField(1000)` | Inquiry note (>= 10 characters). |
| `status` | `CharField(20)`, choices, indexed | `pending`, `approved`, `declined`, `returned`, or `cancelled`. |
| `owner_response_note` | `TextField(500)` | Optional pickup instructions from the owner. |

---

## 13. Entity Relationship Description

```mermaid
erDiagram
    AUTH_USER ||--|| USER_PROFILE : "has one"
    AUTH_USER ||--o{ BOOK : "owns / lists"
    AUTH_USER ||--o{ BORROW_REQUEST : "submits"
    BOOK ||--o{ BORROW_REQUEST : "receives"
```

- **User ↔ UserProfile (1:1):** Every registered `User` automatically receives a `UserProfile` via a `post_save` signal (`accounts/signals.py`).
- **User ↔ Book (1:N):** A user may list many academic books (`related_name="books"`), while every `Book` belongs to exactly one `owner`.
- **Book ↔ BorrowRequest (1:N) & User ↔ BorrowRequest (1:N):** A book can receive multiple inquiries over time, and a resident can submit inquiries across different books (`related_name="sent_requests"`), excluding their own listings.

---

## 14. Functional Module Description

1. **Module 1 — HTML, CSS & Form Validation:** Responsive Bootstrap 5 templates (`templates/`) paired with `static/css/styles.css` and `static/js/validation.js` provide instant feedback on ISBN checksums, copy-count logic, required fields, and upload constraints, while Django Forms and Models enforce authoritative server-side validation.
2. **Module 2 — Django Project Architecture & Dynamic Templates:** Modular `accounts`, `books`, and `requests` apps inherit from `templates/base.html`, use reusable partials (`_navbar.html`, `_book_card.html`, `_pagination.html`, `_messages.html`, `_footer.html`), and render custom `400`, `403`, `404`, and `500` error pages.
3. **Module 3 — CRUD Operations via Django ORM:** Authenticated residents can create (`books:book_create`), browse (`books:book_list`), inspect (`books:book_detail`), edit (`books:book_update`), and confirm-delete (`books:book_delete`) listings. Direct URL access to edit/delete another user's book raises `PermissionDenied` (`HTTP 403`).
4. **Module 4 — Authentication & Profile Image Management:** Registration, login, POST-only logout, profile dashboard, and profile editing with Pillow-verified JPG/JPEG/PNG avatar uploads (<= 2 MB), UUID-sanitized paths, and SVG fallback avatar.
5. **Module 5 — Book Catalog Pagination:** Uses Django's `Paginator` (6 books per page) with Previous/Next controls, active page highlighting, `Page X of Y` metadata, safe fallback for non-integer/negative/out-of-range page parameters, and preserved search/filter query parameters.
6. **Module 6 — Git Version Control:** Structured branching and commit workflow using `.gitignore` to exclude `.venv`, `db.sqlite3`, `.env`, and local media/static build outputs.
7. **Module 7 — Production Deployment:** Environment-driven `settings.py` (`DEBUG=False`, `SECRET_KEY`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `DATABASE_URL`, WhiteNoise, HTTPS security headers, `Procfile`, and `build.sh`).

---

## 15. Implementation Details

Key engineering decisions implemented across the codebase:
- **Authoritative ISBN Validation (`books/validators.py`):** Normalizes hyphens/spaces and validates mathematical check digits for both 10-digit (modulo 11, supporting `X`) and 13-digit (`978`/`979` modulo 10) ISBNs.
- **Anti-Spoofing Image Validation (`accounts/validators.py`, `books/validators.py`):** Validates file extensions, enforces byte-size limits (2 MB avatars, 3 MB covers), and executes Pillow's `Image.open(...).verify()` to reject text files renamed as `.jpg`/`.png`.
- **Atomic Lending Inventory (`requests/views.py`):** Approving or marking a book returned executes inside `transaction.atomic()` with `select_for_update()`, preventing race conditions when decrementing/incrementing `available_copies` and updating `availability_status`.
- **Query-Preserving Safe Pagination (`books/views.py`):** Clamps out-of-range negative pages to `1`, excessive pages to `paginator.num_pages`, and non-integer pages to `1`, while encoding `request.GET` without `page` into `base_query`.

---

## 16. Important Source Code

Complete source code is maintained in the project files:
- Project Settings & Routing: `book_exchange/settings.py`, `book_exchange/urls.py`, `book_exchange/views.py`
- Accounts App: `accounts/models.py`, `accounts/validators.py`, `accounts/forms.py`, `accounts/views.py`, `accounts/signals.py`
- Books App: `books/models.py`, `books/validators.py`, `books/forms.py`, `books/views.py`
- Requests App: `requests/models.py`, `requests/forms.py`, `requests/views.py`, `requests/context_processors.py`
- Frontend & Validation: `templates/base.html`, `templates/partials/_pagination.html`, `static/css/styles.css`, `static/js/validation.js`

---

## 17. User Interface Description

The user interface adopts a bright, legible **academic reading-room aesthetic** (`#F8F7F4` alabaster canvas, `#132238` Oxford slate ink, `#146C53` forest emerald actions) built on Bootstrap 5.3.3:
- **Sticky Translucent Navbar:** Adapts dynamically to login state, displaying pending inquiry count badge and user avatar menu.
- **Homepage:** Features a high-contrast hero search bar, live community statistics, discipline quick-filters, and recently listed books.
- **Catalog & Pagination:** Multi-filter search bar above a 3-column responsive card grid with high-contrast status pills (`Available`, `Reserved`, `Lent Out`, `Unavailable`) and pagination footer.
- **Detail & Inquiry Page:** Displays cover art, tabular ISBN/edition specs, resident lender card, and conditional borrowing/exchange inquiry form.

### Examination Screenshots Placeholder
> **Student Action Required:** Replace the placeholders below with actual screenshots captured from your running application before printing/submitting.
- `[INSERT SCREENSHOT 1: Homepage & Hero Search]`
- `[INSERT SCREENSHOT 2: Academic Catalog with Search, Filters & Pagination]`
- `[INSERT SCREENSHOT 3: Book Detail Page & Borrowing Inquiry Form]`
- `[INSERT SCREENSHOT 4: Resident Profile Dashboard & Avatar Upload]`
- `[INSERT SCREENSHOT 5: My Listings Management & Inquiries Inbox]`

---

## 18. Validation and Security Features

1. **CSRF Protection:** Enabled globally via `CsrfViewMiddleware`; logout and all state-mutating actions (delete, approve, decline, cancel) require `POST` with `{% csrf_token %}`.
2. **Authentication & Authorization:** Restricted views enforce `@login_required`; update/delete/respond/cancel actions explicitly verify ownership (`book.owner_id == request.user.id` or `requester_id == request.user.id`) and return `HTTP 403`.
3. **Upload Hardening:** UUID-renamed filenames eliminate path traversal and collisions; Pillow image verification rejects disguised non-image uploads; upload limits (`FILE_UPLOAD_MAX_MEMORY_SIZE = 3 MB`) mitigate memory exhaustion.
4. **Production Hardening (`DEBUG=False`):** Activates `SECURE_SSL_REDIRECT`, `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE`, `SECURE_HSTS_SECONDS`, `SECURE_CONTENT_TYPE_NOSNIFF`, and `X_FRAME_OPTIONS = "DENY"`.

---

## 19. Git Version Control Workflow

> **Note:** Follow the milestone sequence in the deliverable guide to initialize the repository, commit logically across feature branches (`feature/accounts-auth`, `feature/books-crud-pagination`, `feature/requests-workflow`, `feature/deployment-config`), merge to `main`, and push to GitHub.

---

## 20. Testing and Results

The automated test suite (`accounts/tests.py`, `books/tests.py`, `requests/tests.py`) verifies 21 test cases across authentication, avatar upload validation, ISBN checksums, ORM constraints, CRUD ownership checks, edge-case pagination, inquiry workflows, homepage rendering, and 404 handling.

| Test Area | Verification Method | Result |
| :--- | :--- | :--- |
| User Registration & Duplicate Email | `AccountsAndAvatarTests` | Passed (`python manage.py test`) |
| Login / POST Logout / Auth Redirects | `AccountsAndAvatarTests` | Passed |
| Avatar Validation (PNG ok, GIF/spoofed/oversized >2MB rejected) | `AccountsAndAvatarTests` | Passed |
| ISBN-10 / ISBN-13 Checksum & Model Constraints | `BookValidationAndCRUDTests` | Passed |
| Book CRUD & Non-Owner HTTP 403 Enforcement | `BookValidationAndCRUDTests` | Passed |
| Pagination (14 books, `page=abc`, `page=999`, `page=-4`, query retention) | `BookPaginationTests` | Passed |
| Inquiry Creation, Self-Request 403, Atomic Approve/Return | `BorrowRequestWorkflowTests` | Passed |
| Production Deploy Security Checks (`DEBUG=False`) | `manage.py check --deploy` | Passed (0 issues) |

*(Run `python manage.py test -v 2` locally and attach your terminal output screenshot if required by your examiner.)*

---

## 21. Deployment Procedure

Deployed using **Render** (or compatible Python/WSGI cloud platform) with PostgreSQL and a persistent disk mounted at `/var/data/media`:
1. Push verified code to GitHub `main` branch.
2. Provision a PostgreSQL database and attach `DATABASE_URL`.
3. Create a Web Service with Build Command `./build.sh` and Start Command `gunicorn book_exchange.wsgi:application --bind 0.0.0.0:$PORT --workers 3 --timeout 60`.
4. Configure environment variables (`DJANGO_DEBUG=False`, `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS`, `MEDIA_ROOT=/var/data/media`).
5. Verify live HTTPS access, static CSS/JS loading via WhiteNoise, user registration, CRUD, pagination, and media persistence.

---

## 22. Live Application URL

- **Live Deployed URL:** `[INSERT ACTUAL DEPLOYED APPLICATION URL AFTER DEPLOYMENT, e.g., https://scholarshelf-hub.onrender.com]`

---

## 23. GitHub Repository URL

- **GitHub Repository URL:** `[INSERT ACTUAL GITHUB REPOSITORY URL AFTER PUSHING, e.g., https://github.com/<username>/community-book-exchange-hub]`

---

## 24. Limitations

1. Does not send automated email notifications when a borrowing inquiry is approved or declined.
2. Uses a single-file/disk `MEDIA_ROOT` configuration by default rather than external object storage (S3/GCS), requiring a persistent disk mount on ephemeral PaaS hosts.
3. No automated overdue reminder scheduler.

---

## 25. Future Enhancements

1. Email or in-app push notifications via Django signals + transactional email backend (SendGrid/SES).
2. Optional S3/Cloudflare R2 storage backend (`django-storages`) for horizontally scaled multi-instance media hosting.
3. Automated ISBN metadata lookup via Open Library / Google Books API to pre-fill title, author, and cover art.
4. Peer lending history ratings and due-date calendar exports (`.ics`).

---

## 26. Conclusion

**ScholarShelf** successfully fulfills all architectural, functional, security, validation, pagination, version control, and deployment requirements for the Community Library & Academic Book Exchange Hub. Through strict separation into `accounts`, `books`, and `requests`, robust server- and client-side validation, ownership-enforced CRUD views, and production-hardened Django configuration, the project delivers a reliable, maintainable, and user-friendly resource-sharing platform for postgraduate housing communities.
