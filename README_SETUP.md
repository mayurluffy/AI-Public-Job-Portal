# AI Public Job Portal – Setup Guide

## Requirements

- Windows 10/11
- Python 3.14 (the uploaded project was developed with Python 3.14.5)
- Internet connection for installing Python packages

## 1. Open the project folder

Open PowerShell in the folder that contains `manage.py`.

## 2. Create and activate a virtual environment

```powershell
py -3.14 -m venv project
.\project\Scripts\Activate.ps1
```

If PowerShell blocks activation, run this once for the current PowerShell window:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\project\Scripts\Activate.ps1
```

## 3. Install dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## 4. Check and migrate the database

```powershell
python manage.py check
python manage.py migrate
```

The ZIP includes the SQLite database and uploaded media from the supplied project. Keep `db.sqlite3` and `media` if you want to retain that supplied local data. Back them up before changing or deleting records.

## 5. Start the development server

```powershell
python manage.py runserver
```

Open `http://127.0.0.1:8000/`.

## Email configuration

By default, email messages are written to the terminal using Django's console email backend. This lets you test email-triggering actions without SMTP credentials.

To send real email, set these environment variables in PowerShell before starting the server:

```powershell
$env:EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
$env:EMAIL_HOST = "smtp.gmail.com"
$env:EMAIL_PORT = "587"
$env:EMAIL_USE_TLS = "True"
$env:EMAIL_HOST_USER = "your-email@example.com"
$env:EMAIL_HOST_PASSWORD = "your-app-password"
$env:DEFAULT_FROM_EMAIL = "your-email@example.com"
```

Use an email provider's app password or SMTP credential. Do not put your password in source code or commit it to version control.

## Production deployment warning

The defaults in `settings.py` are for local development. Before deployment, configure `DJANGO_SECRET_KEY`, set `DJANGO_DEBUG=False`, set `DJANGO_ALLOWED_HOSTS` to your real domain(s), configure `DJANGO_CSRF_TRUSTED_ORIGINS` with HTTPS origins, and serve the site over HTTPS. Configure a production database, static/media storage, and SMTP provider before using real users' data.

Example PowerShell values (replace all examples with your real deployment values):

```powershell
$env:DJANGO_SECRET_KEY = "a-long-random-secret-value"
$env:DJANGO_DEBUG = "False"
$env:DJANGO_ALLOWED_HOSTS = "example.com,www.example.com"
$env:DJANGO_CSRF_TRUSTED_ORIGINS = "https://example.com,https://www.example.com"
```

## Notes

- The `project` virtual environment is intentionally not included in the cleaned ZIP. Virtual environments contain machine-specific executables and should be recreated on the target computer.
- The included SQLite database and media files are preserved from the uploaded ZIP.

## Verification already run on this source copy

- Django system check passed.
- Migration consistency check passed.
- All 30 HTML templates compiled.
- 17 automated Django tests passed.

These checks are not a substitute for running the portal in a browser on your Windows computer and verifying your actual email provider and hosting environment.
