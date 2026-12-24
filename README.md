# StudioFlow — Salon & Wellness Studio Management (Week 1)

StudioFlow is a Django web application designed to manage a modern salon and wellness studio: core public pages, user accounts and role-based access, service catalog, staff profiles, appointment requests, customer portal, and admin operations overview.

## Project Abstract

Modern salons and studios often juggle bookings, service lists, staff schedules, and client messages across disconnected tools. StudioFlow brings these workflows into a single structured Django platform using Django views, forms, templates, ORM, and SQLite (no separate REST API required).

## Week 1 Scope & App Structure

| App | Responsibility |
| --- | --- |
| `core` | Public Home, About, Contact inquiry form, custom 403/404 pages, global studio context processor, and `seed_studioflow` command |
| `accounts` | Custom `User` model with roles (`customer`, `staff`, `admin`), registration, login, CSRF-protected POST logout, profile update with avatar upload |
| `services` | `ServiceCategory` and `Service` models, category filtering, search, service detail view |
| `staff` | `StaffProfile` directory and specialist detail pages |
| `customers` | `CustomerProfile` and customer portal dashboard |
| `appointments` | `Appointment` model and booking request form with date/service validation and role-scoped listing |
| `admin_management` | Admin-only operations dashboard (`/manage/`) showing live studio metrics |

## Key Folders

- `StudioFlow/` — Project settings, root URL routing, WSGI/ASGI entry points
- `templates/` — Reusable responsive `base.html`, navbar, footer, error pages, and app templates
- `static/` — CSS design system (`static/css/style.css`), JavaScript (`static/js/main.js`), and image assets
- `media/` — Local uploaded files (ignored by Git except `.gitkeep`)

## Local Setup

```powershell
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure local environment variables
Copy-Item .env.example .env
# Edit .env and set a unique DJANGO_SECRET_KEY

# 3. Apply database migrations
py manage.py migrate

# 4. Seed service categories and services
py manage.py seed_studioflow

# Optional: seed demo staff profiles (reads password from env)
$env:STUDIOFLOW_DEMO_PASSWORD = "YourLocalStrongPassword123!"
py manage.py seed_studioflow --create-demo-staff

# 5. Create an admin superuser (prompts securely for password)
py manage.py createsuperuser

# 6. Run automated tests
py manage.py test

# 7. Start the development server
py manage.py runserver
```

Visit `http://127.0.0.1:8000/`.

## Security & Git Hygiene

- Secret keys and environment flags are loaded from `.env` via `python-dotenv` (never hardcoded in settings).
- `.env`, `db.sqlite3`, `media/*` (except `.gitkeep`), `venv/`, and `__pycache__/` are excluded via `.gitignore`.
- Logout uses POST with CSRF protection.
- Avatar uploads enforce file size (<= 2 MB) and image content type (`JPG`, `PNG`, `WebP`).
- `/manage/` requires an admin role or superuser (`302` redirect for anonymous users, `403` for customers/staff).

## Week 1 Manual Testing Checklist

- [ ] Home (`/`), About (`/about/`), Contact (`/contact/`), Services (`/services/`), and Team (`/staff/`) render with `200 OK`
- [ ] Category filter chips and search input filter services accurately
- [ ] Contact form rejects short messages / invalid email and saves valid submissions
- [ ] Registration rejects duplicate emails and assigns the `customer` role
- [ ] Login redirects to `/accounts/profile/` (or `/manage/` for admins)
- [ ] Unauthenticated requests to `/accounts/profile/`, `/customers/`, `/appointments/`, and `/manage/` redirect to `/accounts/login/`
- [ ] Authenticated customer receives `403 Forbidden` on `/manage/`
- [ ] Booking form rejects past dates and accepts valid future requests
- [ ] Layout adapts cleanly on desktop and mobile (`<= 768px`) with working hamburger navigation
