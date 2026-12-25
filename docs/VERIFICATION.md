# Step 110 — Release verification and acceptance checklist

Release snapshot: 2026-12-25. Based on the supplied source archive at commit `4fed826319d980ec0aeebc0ecd936c2a2062c032`. No production credentials or data were used, and no live service was changed.

## Executed against the updated source

| Check | Result |
| --- | --- |
| Source archive inspection | Passed; source-only delivery excludes credentials, uploaded files, dependencies, build outputs and Git history |
| Python requirements installation / `pip check` | Passed under Python 3.12.16 in the verification workspace (project pins 3.13.15) |
| `python manage.py check` | Passed, no system check issues |
| `python manage.py makemigrations --check --dry-run` | No changes detected; DB history check emitted a connection warning because PostgreSQL was unavailable |
| `python manage.py check --deploy` | Ran with production-style flags, local storage and a generated temporary secret; warnings W005 and W021 for HSTS includeSubDomains/preload (existing settings retained intentionally) |
| Database-independent Django QR tests | 9/9 passed, including signatures, expiry, incorrect interval, inactive institute, QR image, GPS range and accuracy |
| Frontend QR tests | 3/3 passed, including actual pixel decoding of a synthetic QR and input filtering |
| `npm ci` | Passed from the updated lockfile; no existing dependency version changed |
| `npm run lint` | Passed |
| `npm run build` | Passed; entry JS 437.61 kB minified / 137.83 kB gzip; jsQR is a separate 129.94 kB / 47.47 kB gzip chunk |
| Linux `bash build.sh` | Passed dependency installation/check, frontend build, static collection and Django check using temporary local configuration |
| Production-style HTTP smoke checks (Django test client, built files, no DB) | Passed root/login/admin/student/trainer React shells, API public health response, unauthenticated student-management denial, private media denial, unknown API 404 and WhiteNoise JavaScript asset |
| URL catalog | 126 distinct API routes; duplicate password audit path removed |
| Full Django test suite | 104 tests discovered: 85 existing + 19 new. 9 new pure tests passed; 95 database-backed tests not executed here |

The workspace denied the socket required to launch a disposable PostgreSQL instance. Therefore database-backed tests, actual migrations, and query/database integration behavior were not verified in this environment. This is a test-environment limitation, not evidence that those tests passed or failed. The previous 85-test success in the project conversation was from an earlier version; it is not a result of this release run.

No physical camera, live session, live GPS, production database, cloud storage or Render dashboard was exercised. The simulated QR pixel test verifies decoding, not real camera permissions, browser compatibility or mobile usability. The archive is a code-and-documentation deliverable, not a deployment.

## Required local release checks

From the existing project root, with local PostgreSQL configuration (not Neon):

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py migrate
python manage.py test api.test_attendance_qr --verbosity=2
python manage.py test
pip check
cd frontend
npm ci
npm test
npm run lint
npm run build
```

All 104 tests should be discovered in this snapshot; do not infer pass status until the suite finishes with OK. If a test fails, retain the full traceback and fix the issue before deployment. The 10 new integration tests exercise real GPS+QR attendance endpoint rules with synthetic records, including duplicates, invalid/expired codes, admin-only generation, GPS-only, GPS accuracy and GPS lunch.

## End-to-end acceptance (test data only)

Use a dedicated test account/record where possible. Avoid real financial transactions or real student data for smoke tests. Do not delete the production admin or any existing production records.

| Area | Test the following | Expected result |
| --- | --- | --- |
| Login and permissions | Log in separately as admin, trainer, student; try opening another role's API | Correct role dashboard; API denies unauthorized access |
| Password management | Change own password; admin resets a test student's password; log in using temporary password | Previous session invalid; temporary account must change password; audit history records action |
| Student and trainer records | Create and edit synthetic student/trainer including DOB, gender, address, qualification | Both records save, validation errors visible; no duplicate user/code |
| Courses | Add test course, optional poster, topic, trainer assignment and student enrollment | Course visible only in appropriate portals; poster retrievable |
| Attendance — GPS | Verify check-in and check-out inside institute; attempt duplicate, invalid accuracy and outside radius | Valid event records once; invalid event rejected |
| Attendance — QR scanning | Set one or both methods to GPS + QR. Open admin QR on a second screen; scan using a phone on HTTPS | Camera opens after tap; QR decoded, GPS obtained, server records eligible event |
| QR rejection | Try expired QR, other QR, tampered token, missing QR, GPS outside geofence | No attendance record created by invalid request |
| Camera lifecycle | Refuse permission, close scanner, navigate away, background phone browser, reopen | Helpful error; camera released; no unsolicited submissions |
| Lunch | Test GPS-only lunch out/return within configured rules; attempt check-out after lunch out before return | Lunch records distinct; incomplete return prevents daily checkout |
| Fees | On dedicated test enrollment configure fee, discount and installment schedule; record a test payment and view receipt | Balance and totals consistent; duplicate submission rejected |
| Fee cancellation | Cancel the test payment with a reason, review receipt and audit | Payment status cancelled; outstanding recalculated; record kept |
| Fee ownership | Student views own fee/receipt; attempt another student's receipt directly | Own record works; other record denied |
| Leaves | Test application, overlapping dates, review, notifications and cancellation | Invalid overlap rejected; eligible approvals update leave/attendance as designed; audit retained |
| Learning | Admin/trainer creates material for assigned course; trainer updates topic progress | Student sees only entitled material and progress |
| Tasks/presentations | Assign task, submit test link, review; schedule presentation, submit and evaluate | Status, scores and feedback visible to appropriate users only |
| Announcements | Publish test announcement for selected audience; check recipients | Correct audience and read status |
| Reports | View dashboard, apply filters and download financial, attendance, student and course CSV/PDF | Numbers consistent with test records, report outputs open, unauthorized users blocked |
| Cloud media | With explicit test setup, upload a public test poster/logo and a private test signature/seal; try anonymous/student/trainer direct private URLs | Public assets load; only active admin can retrieve protected files |
| Mobile | Try Android Chrome and iOS Safari (if available), portrait and landscape, forms and tables | No unusable horizontal overflow, buttons reachable, camera/GPS usable with permission |
| Render | Verify deployment of intended commit, GET root and API after idle, login and view logs | Correct version served; no persistent 503/500; distinguish cold start from build/runtime issue |

## Completion tracking

| Step | Deliverable / state |
| --- | --- |
| 110.2.5.1 | QR camera scanner implemented; pure tests and build passed; real-phone confirmation pending |
| 110.2.5–110.2.12 | Functional acceptance checklist prepared for relevant attendance, fees, leaves, learning, reports, storage, mobile and production flows; remaining live verification must be done |
| 110.3 | Targeted source fixes, regression tests, dependency/build and production-shell checks completed; full database suite and live deployment pending |
| 111.1 | Project README completed |
| 111.2 | Architecture & ER diagrams completed |
| 111.3 | API documentation completed |
| 111.4 | Local setup, cloud deployment and update instructions completed |

The code/documentation scope is delivered through Step 111.4. Do not label the release fully production-verified until the pending checks are confirmed.
