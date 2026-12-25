# Step 111.4 — Installation, configuration and deployment

## 1. Update your existing EduTrack repository safely

The provided source ZIP is a snapshot, not a database backup. It intentionally excludes `.git`, environment credentials, dependencies, uploaded media and generated assets.

If you already run EduTrack, keep your current project folder and its `.git`, `.env`, `.env.cloud`, `frontend/.env`, virtual environment and media directories. Commit any intended source changes first, make a separate backup, and apply the files listed in [CHANGELOG.md](CHANGELOG.md) from the extracted archive (including the newly added documentation and tests). Do not use a destructive directory mirror, delete your repository, replace credentials or run a database reset.

The archive is based on commit `4fed826319d980ec0aeebc0ecd936c2a2062c032`. If your local source has advanced beyond it, review and merge changed files rather than overwriting later work.

## 2. Local setup (Windows + VS Code Git Bash)

### Prerequisites

- Python version in `.python-version` (3.13.15).
- Node.js version in `.node-version` (24.15.0).
- PostgreSQL and a local database, with permissions to create `btree_gist` and a test database.
- Git and VS Code.

Open the existing repo or extract into a new directory for a fresh installation. The archive has the repository contents directly under its top-level folder.

```bash
cd ~/Desktop/EduTrack
python --version
node --version
npm --version
```

If you do not already have a virtual environment:

```bash
python -m venv venv
source venv/Scripts/activate
python -m pip install -r requirements.txt
```

If you already have one, activate it and install from requirements again. On Linux/macOS activate using `source venv/bin/activate`.

Use pgAdmin or psql to create a local empty PostgreSQL database called `edutrack_db` if required. Keep your existing local database if already configured. The PostgreSQL user must own or have appropriate permissions on this database. Migration `leaves.0002_enable_btree_gist` installs the extension; use a suitable local DB owner if migration reports a permission problem.

### Configure environment variables

Only for a new installation, copy the example:

```bash
cp .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

Copy the generated secret into your **private local .env**. Fill your actual PostgreSQL password. Keep `DEBUG=True`, `SERVE_REACT=False`, `USE_CLOUD_STORAGE=False` for normal local development. Do not commit the file or paste credentials into chat, issue trackers or documentation. Configure the frontend using its existing private .env if present; for the Vite proxy, its API URL should be `/api/`.

```bash
python manage.py check
python manage.py migrate
python manage.py makemigrations --check --dry-run
```

These commands must target the intended local database. A useful non-secret check:

```bash
python manage.py shell -c "from django.db import connection; print('Database:', connection.settings_dict['NAME']); print('Host:', connection.settings_dict['HOST']); connection.ensure_connection(); print('Connected')"
```

### Create an admin (fresh database only)

```bash
python manage.py createsuperuser
python manage.py shell -c "from django.contrib.auth import get_user_model; u=get_user_model().objects.get(username='YOUR_NEW_ADMIN_USERNAME', is_superuser=True); u.role='admin'; u.save(update_fields=['role'])"
```

Replace the placeholder with the actual newly created username. Django's default superuser creation does not set the custom `role`; the explicit assignment is required for EduTrack's role checks. Do not recreate your existing production admin.

### Start both development processes

Terminal 1, repository root:

```bash
source venv/Scripts/activate
python manage.py runserver
```

Terminal 2, repository root:

```bash
cd frontend
npm ci
npm run dev
```

Open http://127.0.0.1:5173/. Django's API status is http://127.0.0.1:8000/api/. The Django admin is at http://127.0.0.1:8000/admin/ in legacy development routing. Production Django admin is at `/django-admin/`, not the React `/admin/` portal.

### Run checks before pushing

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
pip check
cd frontend
npm test
npm run lint
npm run build
cd ..
python manage.py collectstatic --noinput
```

Use local disposable test credentials and media; don't point tests at live production. The database-independent QR subset is `python manage.py test api.test_attendance_qr.AttendanceQrUnitTests`; full QR endpoint suite is `python manage.py test api.test_attendance_qr`.

## 3. Camera and location setup

- In the administrator portal, open **Settings → Attendance Configuration**.
- Set **Check-in Method** and/or **Check-out Method** to **GPS + QR Code**; leave either at GPS Only if QR is not needed.
- Configure institute latitude, longitude and allowed radius in the institute location settings; set the GPS accuracy limit and QR interval. Save.
- Open **Attendance → QR code** in the admin portal. Keep the rotating code visible at the institute.
- On a student's phone, open the deployed HTTPS website, log in, go to **Attendance** and tap **Scan QR and mark check-in** or **Scan QR and mark check-out**.
- Allow camera and precise location permissions. Point the rear camera at the current admin QR display. The scanner closes after decoding and the client obtains GPS before submitting. A success message and recorded time should appear only when the API accepts the action.
- If the code expires, scan the replacement QR (especially when waiting for GPS). The manual token input remains as a fallback if a trusted valid attendance token is available; do not send tokens through unrelated external scanners. The app does not expose the raw token via the QR generation API.
- With GPS-only setting, the scanner is not shown. Lunch Out and Lunch Return remain GPS-only. Students who eat inside need not mark them.

Camera and GPS require HTTPS or a locally trusted context such as localhost. A phone opening a plain HTTP LAN IP generally cannot use these features. The deployed HTTPS site is the simplest real-phone test. Do not weaken browser security to make a LAN test work.

## 4. Production infrastructure (existing Render + Neon + Supabase)

### Database

Keep the existing Neon project. Set production variables in Render using your own current details from the provider. Use a direct PostgreSQL hostname for migration compatibility, according to your existing configuration. Use TLS (`DB_SSLMODE=require`). Never put a database connection URI or password in `render.yaml`, README or GitHub.

Before deploying a schema change, make a recent protected backup of the production DB and confirm recovery access. All current changes in this package are source-level; they introduce no new model migration.

### Public/private storage

Keep the existing Supabase project and its buckets:

- `edutrack-public`: public branding, course posters and other intentionally public assets.
- `edutrack-private`: private institute signature and seal; explicitly disable public bucket access.

Use the S3-compatible endpoint, region, access key and secret from your own Supabase settings (not examples from another project). `USE_CLOUD_STORAGE=True` activates both backends. The private URL is served through Django's authenticated permission check at `/private-media/<path>`; never expose the private bucket itself through a public URL. Uploaded files stored locally before enabling cloud storage do not automatically migrate.

### Render environment variables

Configure these in your existing service's Environment settings. Do not overwrite already-correct live values when updating source.

| Variable | Production value / purpose |
| --- | --- |
| SECRET_KEY | Existing strong private Django secret; keep stable across deployments |
| DEBUG | False |
| SERVE_REACT | True |
| ALLOWED_HOSTS | Your actual Render hostname (no scheme, no path) |
| CSRF_TRUSTED_ORIGINS | Full HTTPS origin of your deployed app, no path |
| SECURE_PROXY_SSL_HEADER_ENABLED | True only behind the trusted Render proxy that securely controls the forwarded protocol |
| DB_NAME | Database name from Neon |
| DB_USER | Database role from Neon |
| DB_PASSWORD | Current private PostgreSQL password |
| DB_HOST | Your Neon database host |
| DB_PORT | 5432, or your actual provider port |
| DB_SSLMODE | require |
| USE_CLOUD_STORAGE | True |
| SUPABASE_URL | Your project URL |
| SUPABASE_S3_ENDPOINT | Project S3 storage endpoint |
| SUPABASE_S3_REGION | Actual region shown by your Supabase project, not necessarily the Blueprint default |
| SUPABASE_S3_ACCESS_KEY | Private S3 key |
| SUPABASE_S3_SECRET_KEY | Private S3 secret |
| SUPABASE_PUBLIC_BUCKET | edutrack-public (or existing public bucket name) |
| SUPABASE_PRIVATE_BUCKET | edutrack-private (or existing private bucket name) |

CORS_ALLOWED_ORIGINS can stay empty for same-origin production. Keep any additional intentional allowed origins explicit; never use a wildcard with authenticated requests. The current Render Blueprint has auto-deploy disabled, so check the deployment setting in your live service.

### Build and start

The existing `build.sh` installs locked Python/npm dependencies, builds React with `VITE_API_BASE_URL=/api/`, collects static files and checks Django. The build command in Render should be:

```bash
bash build.sh
```

The current start command in `render.yaml`:

```bash
python manage.py migrate --noinput && gunicorn config.wsgi:application --bind 0.0.0.0:$PORT --workers 1 --threads 4 --timeout 120
```

The Blueprint declares `/api/` as the HTTP health check endpoint. For an existing manually created service, set the same path in the service settings if you choose to enable it. This simple endpoint checks the web application responds; it does not prove database or storage connectivity. The service should not use Django's development runserver in production.

### Commit and deploy

After applying the release files to your existing repository and executing checks locally:

```bash
git status --short
git diff --stat
git diff --check
git check-ignore -v .env .env.cloud frontend/.env env.txt
git add -A
git diff --cached --stat
git diff --cached --name-only
```

Review staged files. If any secret, backup, uploaded files or unwanted changes appear, unstage them and correct `.gitignore`. Then:

```bash
git commit -m "Complete EduTrack QR attendance and project documentation"
git push origin main
```

Use the existing Render service's deploy controls to deploy the latest pushed commit. Do not create a new Neon database or reset existing users. Watch the build and start logs. Verify the deployed commit and execute the acceptance checks in [VERIFICATION.md](VERIFICATION.md). If the release fails, retain the database and roll back the code release using your Git/hosting workflow; avoid destructive database operations.

## 5. Troubleshooting

| Symptom | What to check |
| --- | --- |
| 503 after idle | Wait for the service to start and check service logs/events. A cloud cold start is one possible cause; a missing React build or unsuccessful migration is another. Verify `/api/` and the root page separately. |
| Empty/white page | Browser console and network errors; Vite build logs; ensure the production `frontend/dist/index.html` and collected `/static/assets/` exist. |
| 403 before login | A session-protected route is expected to reject anonymous access. A forbidden login POST may instead be missing CSRF cookie/token or have a wrong origin. |
| No QR button | Enable GPS + QR for the next eligible check-in/check-out action, ensure the institute location is configured, refresh the page and ensure the student has no approved leave or already-completed daily attendance. |
| QR expired | Scan the fresh rotating code; ensure device has precise location ready. Backend does not accept previous time slots. |
| Camera/GPS permissions | Use HTTPS and allow browser/OS permission. Close the scanner or reload and retry. |
| Database connection failed | Verify local/cloud host, database name, username, password, port and TLS without displaying secrets. |
| Storage errors | Confirm correct bucket permissions, current region and S3 endpoint, and examine logs without leaking credentials. |
| Migration warning | Confirm production settings target the intended DB; do not fake migrations. Fix permissions, connectivity or extension issues. |

Never solve live errors by turning DEBUG on in production, setting ALLOWED_HOSTS to a wildcard, bypassing CSRF or making the private bucket public.
