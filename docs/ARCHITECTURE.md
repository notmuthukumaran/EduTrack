# Step 111.2 — Architecture and entity relationships

## System overview

```mermaid
flowchart LR
    Admin[Admin portal] --> React[React + Tailwind]
    Trainer[Trainer portal] --> React
    Student[Student portal] --> React
    Camera[Phone camera] --> Decoder[jsQR decoder on device]
    Decoder --> React
    GPS[Browser location API] --> React
    React -->|HTTPS JSON / session cookie / CSRF| Django[Django REST Framework]
    Django --> Guard[Middleware + permissions + ownership]
    Guard --> Domain[Views / serializers / forms / services]
    Domain -->|Django ORM / transactions| PG[(PostgreSQL / Neon)]
    Domain -->|File storage backend| Public[(Public Supabase bucket)]
    Domain -->|Authorized streaming| Private[(Private Supabase bucket)]
    Domain --> Exports[CSV / PDF reports]
    Render[Render / Gunicorn] --> Django
    Render --> WhiteNoise[WhiteNoise / built Vite assets]
    WhiteNoise --> React
```

The deployed app serves React and `/api/` from one origin. Axios attaches CSRF tokens to unsafe methods; Django handles authentication and authorization. Vite's development server proxies these routes to Django locally. React's role-specific routing is for user experience; Django is the authority for every protected operation.

## Request flows

### Authentication

1. Client gets `/api/auth/csrf/` and keeps the cookie.
2. Client posts the username and password with `X-CSRFToken` to `/api/auth/login/`.
3. Django authenticates using Axes and the custom User model, checks active account and role, creates/rotates the session and returns a fresh CSRF token.
4. For students, the active session key is stored and a previous student session is invalidated by middleware.
5. A temporary-password flag limits protected actions until the password is changed. Password changes/resets are audited.

### Student GPS + QR attendance

```mermaid
sequenceDiagram
    participant A as Admin
    participant B as Django API
    participant S as Student phone
    participant P as PostgreSQL
    A->>B: GET attendance/qr/
    B-->>A: Signed QR image + remaining seconds
    S->>B: GET attendance/config/ and today/
    B-->>S: Required method and daily status
    S->>S: Decode current QR locally with camera
    S->>S: Obtain precise GPS fix
    S->>B: POST attendance/check-in/ (GPS + qr_token)
    B->>B: Verify active role, signature, purpose, time slot, institute and GPS
    B->>P: Lock student / enforce unique daily record / insert
    B-->>S: 201 record, or validation/conflict response
```

Check-out requires a recorded check-in and completed lunch return if lunch out occurred. Both check-in and check-out can be configured independently as GPS or GPS + QR. Lunch uses GPS only, and lunch out is allowed within institute lunch timings. GPS verification uses Haversine distance and configured accuracy/radius thresholds. The valid QR changes at server time-slot boundaries; a code captured near expiry can be rejected and needs a fresh scan.

### Fees and leaves

- **Fees:** an enrollment has at most one fee account. Admin configures fee/discount, optional installments and records completed payments. Completed payments contribute to paid amount; cancelled payments remain for audit. UUID submission tokens and account row locking protect against duplicate/competing submissions.
- **Leaves:** the student submits a date range; admin reviews the request; approved leave is synchronized with attendance when eligible. PostgreSQL exclusion constraints reject overlapping pending/approved ranges. Notification rows and audit events record the workflow.

## ER diagram — administration and attendance

These are logical relationships derived from the models; fields not relevant to the links are omitted. The database itself is created by the migration files, which are the authoritative schema.

```mermaid
erDiagram
    USER ||--o| STUDENT : "student profile"
    USER ||--o| TRAINER : "trainer profile"
    USER ||--o{ PASSWORD_AUDIT_LOG : "subject"
    USER ||--o{ PASSWORD_VERIFICATION_ATTEMPT : "account"
    STUDENT ||--o{ ENROLLMENT : enrolls
    COURSE ||--o{ ENROLLMENT : contains
    COURSE ||--o{ COURSE_TOPIC : defines
    TRAINER ||--o{ COURSE_TRAINER : assigned
    COURSE ||--o{ COURSE_TRAINER : assigned
    STUDENT ||--o{ ATTENDANCE : records
    ATTENDANCE ||--o{ ATTENDANCE_CORRECTION : history
    STUDENT ||--o{ LEAVE_APPLICATION : applies
    LEAVE_APPLICATION ||--o{ LEAVE_AUDIT_LOG : history
    USER ||--o{ ATTENDANCE_CORRECTION : corrects
    USER ||--o{ LEAVE_AUDIT_LOG : performs
    USER o|--o{ INSTITUTE_SETTINGS : updates
    USER {
        int id PK
        string username UK
        string role
        boolean is_active
        string active_session_key
        boolean must_change_password
    }
    STUDENT {
        int id PK
        int user_id FK,UK
        string student_id UK
        string status
    }
    TRAINER {
        int id PK
        int user_id FK,UK
        string trainer_id UK
        string specialization
        string status
    }
    COURSE {
        int id PK
        string course_code UK
        string course_name
        decimal course_fee
        string status
    }
    ENROLLMENT {
        int id PK
        int student_id FK
        int course_id FK
        date enrollment_date
        decimal agreed_fee
        string status
    }
    ATTENDANCE {
        int id PK
        int student_id FK
        date date
        datetime check_in
        datetime check_out
        datetime lunch_out
        datetime lunch_in
        string status
    }
    LEAVE_APPLICATION {
        int id PK
        int student_id FK
        date start_date
        date end_date
        string status
    }
```

InstituteSettings is a singleton configuration record; InstituteLocation is a separate geofence record with at most one active location, not a foreign key on Attendance.

## ER diagram — fees, learning and communications

```mermaid
erDiagram
    ENROLLMENT ||--o| FEE_ACCOUNT : has
    FEE_ACCOUNT ||--o{ FEE_INSTALLMENT : schedules
    FEE_ACCOUNT ||--o{ FEE_PAYMENT : receives
    FEE_ACCOUNT ||--o{ FEE_AUDIT_LOG : history
    ENROLLMENT ||--o{ STUDENT_TOPIC_PROGRESS : tracks
    COURSE_TOPIC ||--o{ STUDENT_TOPIC_PROGRESS : topic
    COURSE ||--o{ LEARNING_MATERIAL : provides
    COURSE_TOPIC o|--o{ LEARNING_MATERIAL : optional_topic
    ENROLLMENT ||--o{ PRACTICAL_TASK : assigns
    COURSE_TOPIC ||--o{ PRACTICAL_TASK : topic
    PRACTICAL_TASK ||--o{ TASK_SUBMISSION : submissions
    ENROLLMENT ||--o{ STUDENT_PRESENTATION : schedules
    COURSE_TOPIC ||--o{ STUDENT_PRESENTATION : topic
    STUDENT_PRESENTATION ||--o{ PRESENTATION_SUBMISSION : submissions
    ENROLLMENT ||--o{ PROGRESS_AUDIT_LOG : history
    USER ||--o{ NOTIFICATION : recipient
    USER ||--o{ ANNOUNCEMENT : creator
    ANNOUNCEMENT ||--o{ ANNOUNCEMENT_RECIPIENT : delivered_to
    USER ||--o{ ANNOUNCEMENT_RECIPIENT : receives
    COURSE o|--o{ ANNOUNCEMENT : optional_course
    FEE_ACCOUNT {
        int id PK
        int enrollment_id FK,UK
        decimal original_fee
        decimal discount
    }
    FEE_PAYMENT {
        int id PK
        int fee_account_id FK
        uuid submission_token UK
        string receipt_number UK
        decimal amount
        string payment_method
        string status
    }
    STUDENT_TOPIC_PROGRESS {
        int id PK
        int enrollment_id FK
        int topic_id FK
        string status
    }
```

## Key data integrity rules

- User/profile one-to-one relationships; unique student ID, trainer ID and course code.
- Unique student/course enrollment and trainer/course assignment; unique course/topic name.
- Unique student/date attendance; check-out time cannot precede check-in.
- Non-negative agreed/original fees and discounts that do not exceed original fees; positive installments and payments.
- Unique payment submission tokens and receipt numbers; cancellation metadata constraints.
- Date range and review/cancellation metadata constraints for leaves, plus PostgreSQL `btree_gist` overlap protection.
- One active institute location; one institute settings record.

Review the model and migration files before modifying constraints. Most linked administrative and financial entities use protected foreign keys rather than destructive deletion.

## Folder responsibilities

- `frontend/src/pages/`: React pages by role; `components/`: common UI; `api/`: Axios calls; `context/`: authentication; `routes/`: client-side route guards.
- `api/*_views.py`: endpoint orchestration, record scoping and transactions; `*_serializers.py`: transport validation/serialization; `permissions.py`: role checks.
- Django domain apps: data models and migrations, business helpers and retained legacy templates/forms.
- `config/settings.py`: environment and infrastructure configuration. `config/urls.py`: API, authenticated private file endpoint, legacy or React routes.
- `institute_settings/storage.py` and `config/storage_backends.py`: local/cloud storage abstractions.

## Boundaries and trade-offs

The app uses HTTP polling for notifications, not WebSockets. It has one institute configuration per installation, not multi-tenant isolation. GPS depends on device-reported coordinates; QR tokens are shared and rotating, not unique per student. Camera/GPS require a secure browser context. Free hosting can cold-start; exact latency depends on the platform and workload. Learning submissions may use validated external links rather than storing large presentation files.
