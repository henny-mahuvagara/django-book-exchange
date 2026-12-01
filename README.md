# ScholarShelf — Community Library & Academic Book Exchange Hub

A full-stack Django 6 web application designed for postgraduate student housing complexes to catalog, search, lend, and exchange academic textbooks, reference manuals, and examination guides.

## Technology Stack

- **Backend:** Python 3.14, Django 6.1.3, Django ORM
- **Frontend:** HTML5, CSS3, Bootstrap 5.3.3, Vanilla JS progressive validation
- **Database:** SQLite (local development) / PostgreSQL via `dj-database-url` (production)
- **Static & Media:** WhiteNoise (`CompressedManifestStaticFilesStorage`) + Pillow image validation + persistent disk `MEDIA_ROOT`
- **WSGI Server:** Gunicorn

## Local Setup & Execution

```bash
# 1. Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment variables
cp .env.example .env

# 4. Run database migrations
python manage.py migrate

# 5. (Optional) Populate sample academic catalog data for pagination demo
python manage.py seed_demo_data

# 6. Collect static files and verify system checks
python manage.py collectstatic --noinput
python manage.py check

# 7. Run automated test suite
python manage.py test -v 2

# 8. Start local development server
python manage.py runserver
```

## Production Deployment Summary (Render / Railway / Cloud VM)

1. Set `DJANGO_DEBUG=False`, a strong `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS`, and `DATABASE_URL` (PostgreSQL).
2. Attach a persistent disk (e.g., `/var/data/media`) and set `MEDIA_ROOT=/var/data/media` so uploaded avatars and covers survive redeploys.
3. Build command: `./build.sh` (`pip install -r requirements.txt && python manage.py collectstatic --no-input && python manage.py migrate`).
4. Start command: `gunicorn book_exchange.wsgi:application --bind 0.0.0.0:$PORT --workers 3 --timeout 60`.
