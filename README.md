# Library Management

A Django-based library management system for managing books, borrowers, member accounts, and bookshelves.

## Features

- User registration, login, logout, and account management
- Password changes and password-reset emails
- Member library cards
- Admin and member dashboards
- Book search and category filtering
- Book lending and return workflows
- Borrowed-book and member status tracking
- Bookshelf and shelf-item management
- Django admin integration
- Tailwind CSS styling

## Tech Stack

- Python and Django
- SQLite
- Django Tailwind
- Tailwind CSS and DaisyUI
- python-dotenv

## Project Structure

```text
auth_system/        Authentication, customers, and account views
library/            Books, borrowing, and bookshelf features
library_management/ Django project settings and URL configuration
templates/          Shared HTML templates
theme/              Django Tailwind theme and frontend assets
manage.py           Django management entry point
requirements.txt    Python dependencies
```

## Prerequisites

- Python and pip
- Node.js and npm
- A compatible Python interpreter for Django 6.1.3

## Getting Started

### 1. Clone the repository

```powershell
git clone <repository-url>
cd library_management
```

### 2. Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 3. Install Python dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```dotenv
DJANGO_SECRET_KEY=replace-with-a-secret-key
QUOTES_API_KEY=optional-quote-api-key
QUOTES_ENDPOINT=optional-quote-api-endpoint
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
```

`DJANGO_SECRET_KEY` is required. `QUOTES_API_KEY` and `QUOTES_ENDPOINT` are optional quote-service settings. `EMAIL_BACKEND` can be changed to a production email backend when deploying.

Never commit `.env` or real API keys.

### 5. Install and run Tailwind

Install the frontend dependencies and start the Tailwind watcher:

```powershell
python manage.py tailwind install
python manage.py tailwind start
```

Keep the Tailwind watcher running in a separate terminal.

### 6. Apply migrations

```powershell
python manage.py migrate
```

### 7. Create an administrator

```powershell
python manage.py createsuperuser
```

### 8. Start the development server

```powershell
python manage.py runserver
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000).

The Django admin is available at [http://127.0.0.1:8000/admin](http://127.0.0.1:8000/admin).

## Tests

Run the Django test suite:

```powershell
python manage.py test
```

## Development Notes

- The default database is SQLite and uses `db.sqlite3`.
- Uploaded media is stored in the `media/` directory.
- Debug mode and allowed hosts are configured in `library_management/settings.py`.
- Before deployment, set `DEBUG = False`, configure a proper `ALLOWED_HOSTS` list, and use a production-safe email backend and secret key.
