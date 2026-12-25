# EduTrack — Institute Learning & Management System

EduTrack is a full-stack web application for small training institutes. It brings student administration, trainer assignments, attendance, fees, leave management, learning progress and reporting into three role-based portals.

## Features

| Administrator | Trainer | Student |
| --- | --- | --- |
| Manage students, trainers, courses, topics and enrollments | View assigned courses and their students | View personal profile and enrolled courses |
| Configure institute branding, attendance radius, timings and GPS/QR requirements | Manage learning materials and track topic progress for assigned students | Mark GPS or GPS + QR check-in/out; mark GPS-only lunch out/return |
| Manage attendance and correction history, leave review and notifications | Assign and review practical tasks; schedule and evaluate presentations | Apply for leave; view decisions, attendance history and learning materials |
| Configure fees, discounts, installments, payments, receipts and cancellations | View assigned learning records and announcements | View balances, installments, receipts, tasks, presentations and announcements |
| View analytics, reports, CSV/PDF exports, financial and password audit logs | Manage own password | Manage own password |

The student QR scanner reads the rotating code from the admin display using the phone camera. The backend still verifies the signed token, current time slot, institute location, GPS accuracy and daily attendance rules. GPS-only remains available. Lunch attendance never requires QR.

## Technology stack

- **Frontend:** React 19, Vite 8, Tailwind CSS, React Router, TanStack Query, Axios, React Hook Form, Recharts, Sonner, Lucide and jsQR.
- **Backend:** Python 3.13 (project-pinned version), Django 6.1, Django REST Framework, Django ORM, Django Axes, qrcode and ReportLab.
- **Database:** PostgreSQL locally and Neon in production; PostgreSQL range exclusion constraints prevent overlapping active leave.
- **Storage:** local public/private files for development; Supabase S3-compatible public and private buckets in production via django-storages.
- **Deployment:** Render, Gunicorn, WhiteNoise, Git/GitHub. React production assets are served with the Django application.

## Quick start (Windows / Git Bash)

Use a fresh local PostgreSQL database and a private `.env`; do not point local testing at the live Neon database.

```bash
python -m venv venv
source venv/Scripts/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit the root `.env`: set a locally generated SECRET_KEY and the actual local PostgreSQL name, user and password. Then:

```bash
python manage.py migrate
python manage.py check
python manage.py createsuperuser
```

A Django superuser created by the current custom User model defaults to the **student** role; use the following command for a newly created local account before using the Admin portal. Replace the placeholder username and do not run this against production inadvertently.

```bash
python manage.py shell -c "from django.contrib.auth import get_user_model; u=get_user_model().objects.get(username='YOUR_NEW_ADMIN_USERNAME', is_superuser=True); u.role='admin'; u.save(update_fields=['role'])"
python manage.py runserver
```

In another Git Bash terminal:

```bash
cd frontend
npm ci
npm run dev
```

Open http://127.0.0.1:5173/. The Vite development proxy forwards API and media requests to Django at port 8000. If an existing frontend `.env` sets a different API URL, update it to `VITE_API_BASE_URL=/api/` or keep the explicit local backend URL with matching CORS/CSRF settings.

See [Installation and deployment](docs/INSTALLATION_DEPLOYMENT.md) for complete local and Render instructions, including cloud storage and account safety.

## Project structure

```text
EduTrack/
├── accounts/             Custom user, sessions, passwords, audit
├── students/             Student profiles and legacy views
├── trainers/             Trainer profiles and legacy views
├── courses/              Courses, topics, trainer assignments, enrollments
├── attendance/           GPS, signed QR, daily records, corrections
├── fees/                 Fee accounts, installments, payments, receipts
├── leaves/               Applications, approvals, audit, overlap protection
├── learning/             Materials, progress, tasks, presentations
├── notifications/        Notification and announcement data
├── reports/              Reporting and export helpers
├── institute_settings/   Branding, configuration and protected files
├── api/                  DRF endpoints, serializers, permissions and tests
├── config/               Settings, routing, React serving and storage
├── frontend/            React application and npm lockfile
├── docs/                Architecture, API, setup, QA and release notes
├── manage.py
├── requirements.txt
├── .env.example
├── build.sh
└── render.yaml
```

## Documentation

- [System architecture and ER diagrams](docs/ARCHITECTURE.md)
- [REST API reference](docs/API_REFERENCE.md)
- [Installation and deployment](docs/INSTALLATION_DEPLOYMENT.md)
- [Verification and acceptance checklist](docs/VERIFICATION.md)
- [Release notes and changed files](docs/CHANGELOG.md)

## Tests

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
cd frontend
npm ci
npm test
npm run lint
npm run build
```

Run database-backed tests only against a disposable local database configuration. The test runner needs permission to create the separate test database and the `btree_gist` extension. Do not run the test suite on production credentials.

## Security and operational notes

EduTrack uses Django session cookies, CSRF validation, role checks, enrollment and record ownership rules, Django Axes login throttling, student single-session enforcement and password-reset audit records. Fee payment submission tokens and transactions reduce duplicate submissions. Protected institute signature and seal images are stored separately from public media; they must never be included in a public storage bucket. No password or private storage credentials belong in the repository.

QR and GPS are useful controls, not absolute proof of identity or physical presence. The app does not prevent all device location spoofing or code sharing. Staff supervision and reasonable attendance policies remain important. Camera frames are decoded locally and not uploaded.

This repository is intended for institute administration, not payment processing or handling card credentials. The current system records externally received payments; it is not an online payment gateway. Reported balances are calculated from recorded payments.

**Verification:** See the release verification document for the exact tests run against this source and separate real-device/cloud checks that must still be completed.
