# Student Results Portal

A Django-based web application for managing and viewing B.Tech semester results.

## Features

- Student result lookup by semester and roll number
- Admin authentication and protected result uploads
- Bulk result import from Excel spreadsheets
- CAPTCHA-protected result lookup
- Downloadable result PDFs
- Semester, student, subject, and result management

## Tech stack

- Python and Django
- SQLite for local development; PostgreSQL when `DATABASE_URL` is configured
- Pandas and OpenPyXL for Excel processing
- WeasyPrint for PDF generation
- WhiteNoise and Gunicorn for deployment

## Local setup

1. Create and activate a virtual environment.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Set the required environment variables:

   **Windows PowerShell**
   ```powershell
   $env:DJANGO_SECRET_KEY = "replace-with-a-new-local-secret"
   $env:DJANGO_DEBUG = "True"
   ```

   **macOS/Linux**
   ```bash
   export DJANGO_SECRET_KEY="replace-with-a-new-local-secret"
   export DJANGO_DEBUG="True"
   ```

4. Run database migrations and start the development server:

   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

## Environment variables

| Variable | Purpose |
|---|---|
| `DJANGO_SECRET_KEY` | Required Django secret key; never commit it |
| `DJANGO_DEBUG` | Set to `True` only for local development |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated allowed hostnames |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Comma-separated trusted origins, including scheme |
| `DATABASE_URL` | Optional PostgreSQL connection URL; SQLite is used when omitted |
| `EMAIL_HOST_USER` | SMTP account username |
| `EMAIL_HOST_PASSWORD` | SMTP app password or provider credential |
| `DEFAULT_FROM_EMAIL` | Optional sender address |

## Deployment notes

Configure the environment variables in the hosting provider before deployment. Run migrations against the intended database and verify that existing student records have been backed up and migrated before switching from SQLite to PostgreSQL.

**Database note:** the local SQLite database is excluded from version control. A fresh local database is created by running migrations. If you need historical student records, restore them from a verified backup; do not assume they are included in this repository.

## Security

Do not commit secret keys, SMTP credentials, database passwords, private student records, or local environment files. Rotate any credentials that were previously exposed in repository history.
