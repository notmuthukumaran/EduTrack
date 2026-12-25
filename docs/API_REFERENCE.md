# Step 111.3 — REST API reference

## Conventions

Base URL: `/api/`. For local direct API calls use `http://127.0.0.1:8000/api/`; the frontend normally calls the same-origin `/api/` proxy. In production use the deployed HTTPS origin.

- Authentication uses Django sessions, **not JWT or bearer tokens**.
- Obtain `csrftoken` and the JSON `csrfToken` via `GET /api/auth/csrf/` before login. Carry the cookie and send the token in `X-CSRFToken` on POST, PUT, PATCH and other unsafe operations. Login rotates the token and returns the new one.
- JSON is used for most mutations; forms that upload images (course poster, branding) accept multipart form data.
- Route placeholders such as `<int:id>` are Django URL converters. Replace them with the numeric primary key, not the human-readable student/trainer code. `<str:file_format>` accepts a supported export format such as `csv` or `pdf` as documented below.
- Many list APIs use page number pagination (typically 10 records). The basic DRF shape is `count`, `next`, `previous`, `results`; some business-specific endpoints return nested paginated sections with summaries as well.
- Search/filter parameter names depend on endpoint. For example students/trainers accept `search`, `status`, `page`; reports use `course`, `year`, `month` and applicable status/search filters. Frontend request helpers under `frontend/src/api/` demonstrate current full request shapes.
- Common responses: 200 OK, 201 Created, 400 validation error, 401 expired session or invalid login, 403 authentication/CSRF/role denial, 404 missing or out-of-scope record, 409 data conflict, 429 authentication throttling. Django session authentication can return 403 rather than 401 for anonymous requests.
- Error bodies may have `message`, `detail` or field-specific error arrays. A 403 with `code: password_change_required` requires password change; a 401 with `code: session_expired` indicates the student no longer has the active session. A request's success must be checked before displaying completion to the user.

## Examples

All payload examples use fictitious values. Use real authorized IDs and choose dates valid under your institute settings.

### Login and profile

1. `GET /api/auth/csrf/`: returns `{"csrfToken":"..."}` and sets the CSRF cookie.
2. `POST /api/auth/login/` with CSRF header and cookies:

```json
{
  "username": "demo_student",
  "password": "YOUR_PRIVATE_PASSWORD"
}
```

Response contains a message, `user` and `csrfToken`; use `GET /api/auth/me/` to restore a session. User data excludes password hashes. `POST /api/auth/logout/` invalidates the session. Do not use example passwords for real accounts.

### Change or reset password

`POST /api/auth/change-password/` — authenticated user:

```json
{
  "current_password": "CURRENT_PRIVATE_PASSWORD",
  "new_password": "NEW_UNIQUE_PASSWORD",
  "confirm_password": "NEW_UNIQUE_PASSWORD"
}
```

Admin resets a student's or trainer's password with `POST /api/students/123/reset-password/` or `POST /api/trainers/123/reset-password/`. Payload uses `admin_password`, `new_password`, `confirm_password`. Password resets require temporary password change and are logged. The target's new password is never returned in a password history response.

### Admin creates a course

`POST /api/courses/`:

```json
{
  "course_code": "DEMO-PY",
  "course_name": "Python Development",
  "description": "Fundamentals and practical projects.",
  "duration_months": 3,
  "course_fee": "12000.00"
}
```

A poster is optional; use multipart for the image. An enrollment is created with `POST /api/courses/1/enrollments/` and fields `student`, `enrollment_date`, `agreed_fee`. The course ID is in the path.

### Attendance

Get `GET /api/attendance/config/` and `GET /api/attendance/today/` as a student. For GPS-only check-in:

```json
{
  "latitude": "13.000000",
  "longitude": "80.000000",
  "accuracy": 15
}
```

The numbers above are illustrative only; the frontend uses browser-provided coordinates and sends real precision. `POST /api/attendance/check-in/`; response contains `success`, `message`, `attendance`. For GPS + QR, add `"qr_token": "SIGNED_CURRENT_CODE_FROM_ADMIN_DISPLAY"` with the actual scanned token. The API rejects missing, forged and expired codes when QR is required. Check-out uses the same payload shape and its separately configured method. Lunch out/return use only GPS. Verify-only endpoints do not record attendance. An admin accesses rotating QR image through `GET /api/attendance/qr/`, which returns `image`, `remaining_seconds`, `interval` and `success`, not the raw token.

### Fee payment and receipt

Admin posts to `/api/fees/accounts/1/payments/` with `submission_token` (a fresh UUID for the new form), `amount`, `payment_date`, `payment_method`, optional `transaction_reference` and `remarks`. The UUID protects against resubmitting the same form; do not regenerate it just to bypass duplicate prevention. Valid methods include cash, upi, bank_transfer, cheque, card and other. This records a payment already received, not a charge.

`GET /api/fees/payments/1/receipt/` returns JSON receipt information. Admins can access all receipts; an active student can access only their own. Trainers cannot access the financial portal.

### Leave application

Student posts to `/api/student/leaves/` with `leave_type`, `start_date`, `end_date`, and `reason`. Supported leave types: sick, personal, emergency, other. The backend sets the student and pending status, checks date range and overlap. Admin uses the review endpoint rather than editing the status from the student's request.

### Report download

`GET /api/reports/export/student-performance/csv/?year=2026&month=12` — Admin only. Other consolidated report types: `attendance-leave`, `financial`, `course-performance`, `trainer-performance`. Change format to `pdf` for PDF. Individual consolidated student PDF/CSV: `GET /api/reports/students/<int:id>/export/<str:file_format>/`. Treat exports as sensitive institutional data; do not upload them to the public media bucket.

## Route catalog

The table below is generated from the actual URL configuration and DRF decorators in this release. Permissions indicate endpoint-level access. **Authenticated** is not unrestricted: receipt, learning, notification and announcement endpoints additionally apply role, active profile, enrollment, assignment or recipient checks in the view. Review view/serializer/form code for business validation and per-method permissions.

### Authentication and dashboard

| Path | Methods | Access |
| --- | --- | --- |
| `/api/` | GET | Public |
| `/api/auth/csrf/` | GET | Public |
| `/api/auth/login/` | POST | Public (CSRF required) |
| `/api/auth/logout/` | POST | Authenticated (scoped) |
| `/api/auth/me/` | GET | Authenticated (scoped) |
| `/api/auth/admin/` | GET | Admin |
| `/api/auth/trainer/` | GET | Trainer |
| `/api/auth/student/` | GET | Student |
| `/api/dashboard/` | GET | Authenticated (scoped) |
| `/api/auth/change-password/` | POST | Authenticated (scoped) |
| `/api/auth/password-audit/` | GET | Admin |

### Students and trainers

| Path | Methods | Access |
| --- | --- | --- |
| `/api/students/` | GET, POST | Admin |
| `/api/students/profile/` | GET | Student |
| `/api/students/<int:id>/` | GET, PUT, PATCH | Admin |
| `/api/students/<int:id>/status/` | PATCH | Admin |
| `/api/trainers/` | GET, POST | Admin |
| `/api/trainers/profile/` | GET | Trainer |
| `/api/trainers/<int:id>/` | GET, PUT, PATCH | Admin |
| `/api/trainers/<int:id>/status/` | PATCH | Admin |
| `/api/students/<int:id>/reset-password/` | POST | Admin |
| `/api/trainers/<int:id>/reset-password/` | POST | Admin |

### Courses and enrollment

| Path | Methods | Access |
| --- | --- | --- |
| `/api/courses/` | GET, POST | Admin |
| `/api/courses/<int:id>/` | GET, PUT, PATCH | Admin |
| `/api/courses/<int:id>/status/` | PATCH | Admin |
| `/api/courses/<int:course_id>/topics/` | GET, POST | Admin |
| `/api/courses/<int:course_id>/topics/<int:topic_id>/` | GET, PUT, PATCH | Admin |
| `/api/courses/<int:course_id>/syllabus/` | GET | Authenticated (scoped) |
| `/api/courses/<int:course_id>/trainers/` | GET, POST | Admin |
| `/api/courses/<int:course_id>/trainers/available/` | GET | Admin |
| `/api/courses/<int:course_id>/trainers/<int:assignment_id>/status/` | PATCH | Admin |
| `/api/courses/<int:course_id>/enrollments/` | GET, POST | Admin |
| `/api/courses/<int:course_id>/students/available/` | GET | Admin |
| `/api/courses/<int:course_id>/enrollments/<int:enrollment_id>/` | GET, PATCH | Admin |
| `/api/student/courses/` | GET | Student |
| `/api/student/courses/<int:course_id>/` | GET | Student |
| `/api/trainer/courses/` | GET | Trainer |
| `/api/trainer/courses/<int:course_id>/` | GET | Trainer |

### Attendance

| Path | Methods | Access |
| --- | --- | --- |
| `/api/attendance/config/` | GET | Student |
| `/api/attendance/verify-gps/` | POST | Student |
| `/api/attendance/location/` | GET | Admin |
| `/api/attendance/qr/` | GET | Admin |
| `/api/attendance/verify-qr/` | POST | Student |
| `/api/attendance/today/` | GET | Student |
| `/api/attendance/check-in/` | POST | Student |
| `/api/attendance/check-out/` | POST | Student |
| `/api/attendance/lunch-out/` | POST | Student |
| `/api/attendance/lunch-return/` | POST | Student |
| `/api/attendance/manage/` | GET, POST | Admin |
| `/api/attendance/manage/students/available/` | GET | Admin |
| `/api/attendance/manage/<int:id>/` | GET, PUT, PATCH | Admin |
| `/api/attendance/manage/<int:id>/corrections/` | GET | Admin |
| `/api/attendance/history/` | GET | Student |
| `/api/attendance/analytics/` | GET | Admin |

### Fees

| Path | Methods | Access |
| --- | --- | --- |
| `/api/fees/enrollments/` | GET | Admin |
| `/api/fees/enrollments/<int:enrollment_id>/configure/` | GET, POST | Admin |
| `/api/fees/accounts/<int:id>/` | GET, PATCH | Admin |
| `/api/fees/accounts/<int:id>/installments/` | GET, POST | Admin |
| `/api/fees/installments/<int:installment_id>/` | GET, PATCH | Admin |
| `/api/fees/accounts/<int:id>/payments/` | GET, POST | Admin |
| `/api/fees/payments/<int:payment_id>/cancel/` | GET, POST | Admin |
| `/api/fees/payments/<int:payment_id>/receipt/` | GET | Authenticated (scoped) |
| `/api/fees/accounts/<int:id>/audit/` | GET | Admin |
| `/api/student/fees/` | GET | Student |
| `/api/student/fees/<int:id>/` | GET | Student |
| `/api/fees/analytics/` | GET | Admin |
| `/api/fees/pending/` | GET | Admin |
| `/api/fees/accounts/<int:id>/tracking/` | GET | Admin |
| `/api/fees/analytics/export/` | GET | Admin |

### Leaves

| Path | Methods | Access |
| --- | --- | --- |
| `/api/student/leaves/` | GET, POST | Student |
| `/api/student/leaves/<int:id>/` | GET | Student |
| `/api/student/leaves/<int:id>/cancel/` | POST | Student |
| `/api/leaves/` | GET | Admin |
| `/api/leaves/<int:id>/` | GET | Admin |
| `/api/leaves/<int:id>/review/` | POST | Admin |
| `/api/leaves/<int:id>/cancel/` | POST | Admin |
| `/api/leaves/<int:id>/audit/` | GET | Admin |
| `/api/leaves/analytics/` | GET | Admin |
| `/api/leaves/analytics/export/` | GET | Admin |

### Learning and presentations

| Path | Methods | Access |
| --- | --- | --- |
| `/api/learning/dashboard/` | GET | Authenticated (scoped) |
| `/api/learning/materials/` | GET | Authenticated (scoped) |
| `/api/learning/materials/options/` | GET | Admin or trainer |
| `/api/learning/materials/create/` | POST | Admin or trainer |
| `/api/learning/materials/<int:id>/` | GET, PATCH | Authenticated (scoped) |
| `/api/learning/materials/<int:id>/status/` | POST | Admin or trainer |
| `/api/learning/progress/` | GET | Authenticated (scoped) |
| `/api/learning/progress/<int:enrollment_id>/` | GET | Authenticated (scoped) |
| `/api/learning/progress/<int:enrollment_id>/topics/<int:topic_id>/` | POST | Trainer |
| `/api/learning/tasks/` | GET | Authenticated (scoped) |
| `/api/learning/tasks/options/` | GET | Trainer |
| `/api/learning/tasks/assign/<int:enrollment_id>/` | POST | Trainer |
| `/api/learning/tasks/<int:id>/` | GET | Authenticated (scoped) |
| `/api/learning/tasks/<int:id>/submit/` | POST | Student |
| `/api/learning/tasks/<int:id>/review/` | POST | Trainer |
| `/api/learning/presentations/` | GET | Authenticated (scoped) |
| `/api/learning/presentations/schedule/<int:enrollment_id>/` | POST | Trainer |
| `/api/learning/presentations/<int:id>/` | GET | Authenticated (scoped) |
| `/api/learning/presentations/<int:id>/submit/` | POST | Student |
| `/api/learning/presentations/<int:id>/evaluate/` | POST | Trainer |
| `/api/learning/presentations/<int:id>/status/` | POST | Trainer |
| `/api/learning/analytics/` | GET | Admin |
| `/api/learning/analytics/export/` | GET | Admin |
| `/api/learning/audit-history/` | GET | Admin |

### Notifications and announcements

| Path | Methods | Access |
| --- | --- | --- |
| `/api/notifications/` | GET | Authenticated (scoped) |
| `/api/notifications/preview/` | GET | Authenticated (scoped) |
| `/api/notifications/<int:id>/read/` | POST | Authenticated (scoped) |
| `/api/notifications/read-all/` | POST | Authenticated (scoped) |
| `/api/announcements/` | GET | Admin |
| `/api/announcements/options/` | GET | Admin |
| `/api/announcements/create/` | POST | Admin |
| `/api/announcements/<int:id>/` | GET, PUT | Admin |
| `/api/announcements/<int:id>/action/` | POST | Admin |
| `/api/announcements/mine/` | GET | Authenticated (scoped) |
| `/api/announcements/mine/<int:id>/` | GET, POST | Authenticated (scoped) |

### Reports

| Path | Methods | Access |
| --- | --- | --- |
| `/api/reports/dashboard/` | GET | Admin |
| `/api/reports/student-performance/` | GET | Admin |
| `/api/reports/attendance-leave/` | GET | Admin |
| `/api/reports/financial/` | GET | Admin |
| `/api/reports/course-performance/` | GET | Admin |
| `/api/reports/trainer-performance/` | GET | Admin |
| `/api/reports/students/` | GET | Admin |
| `/api/reports/students/<int:id>/` | GET | Admin |
| `/api/reports/export/<str:report_type>/<str:file_format>/` | GET | Admin |
| `/api/reports/students/<int:id>/export/<str:file_format>/` | GET | Admin |

### Institute configuration

| Path | Methods | Access |
| --- | --- | --- |
| `/api/settings/branding/` | GET | Public |
| `/api/settings/institute/` | GET, PATCH | Admin |
| `/api/settings/location/` | GET, PATCH | Admin |

### Protected media (outside /api/)

`GET /private-media/<path:file_path>` serves only the current authorized institute signature/seal to an active administrator. Private storage objects should not be publicly accessible. This application does not rely on a public signed media URL to enforce access.
