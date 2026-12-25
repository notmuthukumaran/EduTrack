# EduTrack file guide — Step 111.4

This release is based on your uploaded `EduTrack_Current.zip` (commit `4fed826319d980ec0aeebc0ecd936c2a2062c032`). The new package contains the complete project source with the QR scanner, fixes, regression tests and documentation.

## 1. Back up before copying

Open VS Code using your current EduTrack folder. In Git Bash:

```bash
cd ~/Desktop/EduTrack
git status --short
git rev-parse HEAD
```

Review any uncommitted changes. Preserve your existing repository, private credentials, local database and media. Save a separate backup if needed. If HEAD differs from the base commit above, compare and merge the changed files listed in `docs/CHANGELOG.md` instead of blindly overwriting newer work.

## 2. Extract the ZIP

Extract **EduTrack_Step_111_4.zip** to a separate temporary folder. If your current source matches the base commit and you have no later work, copy the extracted source contents into your existing `EduTrack` folder and allow matching **source files** to be replaced. Do not delete the old project folder. The ZIP contains no .git, private .env files, venv, node_modules, user records, media or private_media; these must remain where they are.

If you already have `frontend/.env`, leave credentials/private values untouched; set `VITE_API_BASE_URL=/api/` for the new proxy if you want that configuration.

## 3. Run checks on your local machine

With your local PostgreSQL database, not the live Neon configuration:

```bash
cd ~/Desktop/EduTrack
source venv/Scripts/activate
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py migrate
python manage.py test
cd frontend
npm ci
npm test
npm run lint
npm run build
```

104 backend tests are discoverable in this source, including the earlier 85 and new QR regression tests. The pure QR tests and frontend build passed during package creation, but database-backed tests need your PostgreSQL server. Check for final OK rather than assuming pass.

## 4. Commit and push after confirming local behavior

From the repository root:

```bash
cd ~/Desktop/EduTrack
git status --short
git diff --stat
git diff --check
git add -A
git diff --cached --name-only
```

Review the staged names carefully. Do not commit your `.env`, `.env.cloud`, database backups, uploaded files or any secret. When you are satisfied:

```bash
git commit -m "Complete EduTrack QR attendance and project documentation"
git push origin main
```

Then deploy the latest commit to the existing Render service. Keep the existing Neon DB, admin account, cloud storage and environment variables. No data reset is needed.

## 5. Test the QR scanner using a phone

1. Admin portal → Settings → Attendance Configuration → set Check-in Method or Check-out Method to GPS + QR Code.
2. Save and keep the institute geofence configuration valid.
3. Admin → Attendance → QR Code: display the rotating code.
4. Open your deployed HTTPS website on a student's phone and log in.
5. Student → Attendance → Scan QR and mark check-in/out. Allow the camera and precise location.
6. Scan the current code and wait for the GPS/attendance confirmation. If code expires, scan again. Verify the recorded timestamp.

GPS-only mode remains available; Lunch Out and Lunch Return always use GPS. If the scanner is absent, check that the next eligible attendance event is configured for GPS + QR (and the student has not already completed that event).

## 6. Documentation included

| File | Content |
| --- | --- |
| README.md | Project overview, roles, stack, quick setup |
| docs/ARCHITECTURE.md | Architecture, flows and ER diagrams |
| docs/API_REFERENCE.md | REST API usage and 126 unique endpoints |
| docs/INSTALLATION_DEPLOYMENT.md | Local setup and Render/Neon/Supabase deployment |
| docs/VERIFICATION.md | Actual checks, test commands and live acceptance checklist |
| docs/CHANGELOG.md | Exact changed and added source files |

No production deployment, real camera test or full DB suite was performed in this workspace. Follow the acceptance checklist to confirm the release with your actual local PostgreSQL and deployed website.
