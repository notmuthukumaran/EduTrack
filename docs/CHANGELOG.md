# Release changes — Steps 110–111.4

Base: user-provided source archive at commit `4fed826319d980ec0aeebc0ecd936c2a2062c032`.

## What changed

- **Student attendance:** added a mobile-friendly camera scanner using the jsQR decoder. The scanner opens only through an explicit student action, prefers the rear camera, validates token shape, handles denied permission/no camera, closes after decode and cleans up camera tracks on close, route teardown, hidden page and timeout. It submits through the existing GPS + QR action; GPS is still obtained and server-side validation unchanged in intent. Manual token entry is retained.
- **Performance:** dynamically import jsQR only when opening the scanner. Existing route-based lazy loading retained; the initial JS chunk remained 437.61 kB in the verified build.
- **Backend correctness:** made admin QR countdown correspond to the actual signed time slot. Aligned the GPS serializer range with institute settings (up to 100 m); the configured limit is still enforced on the server, so existing stricter values remain in effect.
- **Regression testing:** added 10 database-backed endpoint tests and 9 pure Django tests; added 3 Node tests, including decoding an actual synthetic QR image.
- **Development:** Vite proxies API and local public/private media to Django; example environment uses same-origin API. Added sanitized root `.env.example`.
- **Deployment:** build shell script normalized to LF; Git attributes enforce LF for scripts. Render Blueprint declares health check path `/api/`. No existing hosting service was modified.
- Removed the duplicate password audit URL entry (the remaining route preserves its name and path). Removed stale generated build-error and accidental Git diff-stat text from the source ZIP.
- Completed README and architecture/ER, API, setup/deployment and verification documentation.

## Files to add

| File | Purpose |
| --- | --- |
| `.env.example` | Safe sample environment (no credentials) |
| `.gitattributes` | Linux shell script line-ending policy |
| `api/test_attendance_qr.py` | Database-backed and pure attendance regression tests |
| `frontend/src/components/common/AttendanceQrScanner.jsx` | Camera acquisition, local decoding, cleanup and user feedback |
| `frontend/src/utils/attendanceQr.js` | Token shape validation |
| `frontend/tests/attendance-qr.test.mjs` | Decoder and token handling tests |
| `frontend/tests/attendance-qr-fixture.json` | Synthetic QR matrix, not a real attendance credential |
| `docs/ARCHITECTURE.md` | Architecture and ER diagrams |
| `docs/API_REFERENCE.md` | Actual route catalog and examples |
| `docs/INSTALLATION_DEPLOYMENT.md` | Local setup, cloud deployment, QR use and troubleshooting |
| `docs/VERIFICATION.md` | Executed checks and pending acceptance |
| `docs/CHANGELOG.md` | Change list |
| `docs/FILE_GUIDE.md` | Safe application guide for the existing repository |

## Existing files to replace or merge

| File | Change |
| --- | --- |
| `.gitignore` | Ignore old generated frontend build-error file |
| `README.md` | Project overview and setup |
| `api/attendance_serializers.py` | GPS accuracy upper bound consistent with settings |
| `api/attendance_views.py` | QR countdown from signed slot and import cleanup |
| `api/urls.py` | Remove duplicate password audit route |
| `attendance/qr_utils.py` | Generate token with an explicit timestamp/interval when supplied |
| `build.sh` | Normalize shell script to LF |
| `frontend/.env.example` | Default Vite proxy API URL |
| `frontend/README.md` | EduTrack-specific frontend documentation |
| `frontend/package.json` | Add pinned jsQR dependency and Node test command |
| `frontend/package-lock.json` | Lock jsQR 1.4.0; existing versions unchanged |
| `frontend/src/pages/student/StudentAttendance.jsx` | Integrate scanner, keep manual fallback and eligibility checks |
| `frontend/vite.config.js` | Proxy API and media requests locally |
| `render.yaml` | Add API health check path |

Two obsolete generated text files are omitted from the archive: `frontend/build-error.txt` and the root file named `and Analytics` followed by a private-use Unicode character. If present in your repo, remove only those generated text files after confirming they are not needed. The app does not reference them.

## Preserved without changes

Existing role/authentication model, migrations, PostgreSQL/Neon records, Supabase storage logic, public/private media policy, trainer data fix, course management, fee/leave workflows, learning and reports. No QR-only mode was added: current institute choices remain GPS and GPS+QR. No schema migration is needed for this change. No external service or live data was accessed or modified.

## Verification limits

See [VERIFICATION.md](VERIFICATION.md). A real database, physical phone and cloud deployment must still be verified by the operator before declaring production acceptance.
