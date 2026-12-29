# StudioFlow — Salon & Wellness Studio Management

StudioFlow is a Django web application designed to manage a modern salon and wellness studio: public salon website, service catalog, specialist directory, customer accounts, appointment requests, and admin operations overview.

## Progress Summary

- **Week 1 — Project Initialization & Django Setup:** Created the `StudioFlow` project with 7 modular Django apps (`core`, `accounts`, `services`, `staff`, `customers`, `appointments`, `admin_management`), environment-based config (`.env`), SQLite migrations, static/media structure, reusable `base.html`, `seed_studioflow` command, and editorial studio/service imagery.
- **Week 2 — Public Website & Salon Information:** Upgraded the responsive layout with a top contact/hours bar, accessible skip link, active `aria-current="page"` navigation, direct **Book Now** CTA, shared opening-hours schedule, richer **Home**, **About**, **Services Overview** (category counts + sorting + card booking links), **Staff Introduction** (specialty banners + monogram/uploaded portrait support + specialist booking links), and upgraded **Contact** page (topic selector + phone validation).

## App Structure

| App | Responsibility |
| --- | --- |
| `core` | Public Home, About, Contact inquiry form (`topic`, optional `phone`), custom 403/404 pages, global studio metadata & schedule context processor, `seed_studioflow` command |
| `accounts` | Custom `User` model (`customer`, `staff`, `admin`), registration, login, CSRF-protected POST logout, profile update with avatar upload |
| `services` | `ServiceCategory` and `Service` catalog, counts, category filtering, sorting, search, detail view, static fallback imagery |
| `staff` | `StaffProfile` directory, specialist detail pages, uploaded photo or specialty banner fallback |
| `customers` | `CustomerProfile` and customer portal dashboard |
| `appointments` | `Appointment` model and booking request form (`?service=` and `?staff=` pre-selection) with date/service validation |
| `admin_management` | Admin-only operations dashboard (`/manage/`) showing live studio metrics |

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
py manage.py test -v 2

# 7. Start the development server
py manage.py runserver
```

Visit `http://127.0.0.1:8000/`.

## Security & Git Hygiene

- Secret keys and environment flags are loaded from `.env` via `python-dotenv` (never hardcoded).
- `.env`, `db.sqlite3`, `media/*` (except `.gitkeep`), `venv/`, and `__pycache__/` are excluded via `.gitignore`.
- Logout uses POST with CSRF protection.
- Avatar uploads validate image integrity (`ImageField`) and enforce size/type limits.
- `/manage/` requires an admin role or superuser (`302` redirect for anonymous users, `403` for customers/staff).

## Week 2 Manual Testing Checklist

- [ ] Top contact bar, navigation (**Book Now** CTA), and footer contact/hours render cleanly across desktop and mobile
- [ ] Home (`/`), About (`/about/`), Services (`/services/`), Team (`/staff/`), and Contact (`/contact/`) return `200 OK`
- [ ] Service category chips display active service counts; sorting (`featured`, `price_asc`, `price_desc`, `duration`) and search work accurately
- [ ] Clicking **Book** on a service or **Request Visit** on a specialist passes `?service=` / `?staff=` into `/appointments/book/`
- [ ] Contact form rejects invalid phone numbers, short names/messages, and invalid emails, and saves valid inquiries with topic
- [ ] Invalid query parameters (unknown category slug, unknown sort key, non-numeric `?staff=abc`) fail safely with no 500 error
- [ ] Responsive layout adapts cleanly on desktop, tablet (`<= 960px`), and mobile (`<= 768px`) with working mobile menu toggle
