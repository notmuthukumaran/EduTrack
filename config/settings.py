import os
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv
from django.core.exceptions import ImproperlyConfigured


BASE_DIR = Path(__file__).resolve().parent.parent

ENV_FILE = os.getenv(
    'DJANGO_ENV_FILE',
    '.env'
)

load_dotenv(
    BASE_DIR / ENV_FILE,
    override=False
)


# ==================================================
# Environment Configuration
# ==================================================

def env_bool(name, default=False):

    return os.getenv(
        name,
        str(default)
    ).strip().lower() in ('true', '1', 'yes')


def env_list(name, default=''):

    return [
        value.strip()
        for value in os.getenv(name, default).split(',')
        if value.strip()
    ]


SECRET_KEY = os.getenv('SECRET_KEY')

if not SECRET_KEY:
    raise ImproperlyConfigured(
        'SECRET_KEY must be configured.'
    )


DEBUG = env_bool('DEBUG', False)

ALLOWED_HOSTS = env_list(
    'ALLOWED_HOSTS',
    'localhost,127.0.0.1' if DEBUG else ''
)

if not DEBUG and not ALLOWED_HOSTS:
    raise ImproperlyConfigured(
        'ALLOWED_HOSTS must be configured in production.'
    )


# ==================================================
# Installed Applications
# ==================================================

INSTALLED_APPS = [

    # Django Applications

    'django.contrib.admin',
    'django.contrib.postgres',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # EduTrack Applications

    'accounts',
    'students',
    'trainers',
    'courses',
    'attendance',
    'fees',
    'leaves',
    'notifications',
    'learning',
    'reports',
    'institute_settings',

    # REST API Applications

    'rest_framework',
    'corsheaders',
    'api',
    'axes',

]


# ==================================================
# Middleware
# ==================================================

MIDDLEWARE = [

    'django.middleware.security.SecurityMiddleware',

    'whitenoise.middleware.WhiteNoiseMiddleware',

    'corsheaders.middleware.CorsMiddleware',

    'django.contrib.sessions.middleware.SessionMiddleware',

    'django.middleware.common.CommonMiddleware',

    'django.middleware.csrf.CsrfViewMiddleware',

    'django.contrib.auth.middleware.AuthenticationMiddleware',

    'django.contrib.messages.middleware.MessageMiddleware',

    'accounts.middleware.SingleSessionMiddleware',

    'django.middleware.clickjacking.XFrameOptionsMiddleware',

    'axes.middleware.AxesMiddleware',

]

# ==================================================
# URL and Template Configuration
# ==================================================

ROOT_URLCONF = 'config.urls'

TEMPLATES = [

    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',

        'DIRS': [],

        'APP_DIRS': True,

        'OPTIONS': {

            'context_processors': [

                'django.template.context_processors.request',

                'django.contrib.auth.context_processors.auth',

                'django.contrib.messages.context_processors.messages',

            ],

        },

    },

]

WSGI_APPLICATION = 'config.wsgi.application'


# ==================================================
# PostgreSQL Database
# ==================================================

DATABASES = {

    'default': {

        'ENGINE': 'django.db.backends.postgresql',

        'NAME': os.getenv('DB_NAME'),

        'USER': os.getenv('DB_USER'),

        'PASSWORD': os.getenv('DB_PASSWORD'),

        'HOST': os.getenv('DB_HOST'),

        'PORT': os.getenv('DB_PORT', '5432'),

        'OPTIONS': {
            'sslmode': os.getenv('DB_SSLMODE', 'prefer'),
        },

        'CONN_MAX_AGE': 0,

    },

}


# ==================================================
# Password Validation
# ==================================================

AUTH_PASSWORD_VALIDATORS = [

    {
        'NAME': (
            'django.contrib.auth.password_validation.'
            'UserAttributeSimilarityValidator'
        ),
    },

    {
        'NAME': (
            'django.contrib.auth.password_validation.'
            'MinimumLengthValidator'
        ),
    },

    {
        'NAME': (
            'django.contrib.auth.password_validation.'
            'CommonPasswordValidator'
        ),
    },

    {
        'NAME': (
            'django.contrib.auth.password_validation.'
            'NumericPasswordValidator'
        ),
    },

]


# ==================================================
# Internationalization
# ==================================================

LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'Asia/Kolkata'

USE_I18N = True

USE_TZ = True


# ==================================================
# Static and Media Files
# ==================================================

STATIC_URL = '/static/'

STATIC_ROOT = BASE_DIR / 'staticfiles'


# React Production Build

FRONTEND_DIST = BASE_DIR / 'frontend' / 'dist'

STATICFILES_DIRS = []

if FRONTEND_DIST.exists():

    STATICFILES_DIRS.append(
        FRONTEND_DIST
    )
# React Frontend Serving

SERVE_REACT = env_bool(
    'SERVE_REACT',
    not DEBUG
)


# Static File Storage

STORAGES = {

    'default': {

        'BACKEND': (
            'django.core.files.storage.FileSystemStorage'
        ),

    },

    'staticfiles': {

        'BACKEND': (
            'whitenoise.storage.CompressedStaticFilesStorage'
        ),

    },

}


# Persistent Media Storage

MEDIA_URL = '/media/'

MEDIA_ROOT = Path(
    os.getenv(
        'MEDIA_ROOT',
        str(BASE_DIR / 'media')
    )
)


# Private Media Storage

PRIVATE_MEDIA_URL = '/private-media/'

PRIVATE_MEDIA_ROOT = Path(
    os.getenv(
        'PRIVATE_MEDIA_ROOT',
        str(BASE_DIR / 'private_media')
    )
)


# ==================================================
# Supabase Cloud Storage
# ==================================================

USE_CLOUD_STORAGE = env_bool('USE_CLOUD_STORAGE', False)

if USE_CLOUD_STORAGE:

    required_storage_variables = (
        'SUPABASE_URL',
        'SUPABASE_S3_ENDPOINT',
        'SUPABASE_S3_REGION',
        'SUPABASE_S3_ACCESS_KEY',
        'SUPABASE_S3_SECRET_KEY',
        'SUPABASE_PUBLIC_BUCKET',
        'SUPABASE_PRIVATE_BUCKET',
    )

    for variable in required_storage_variables:
        if not os.getenv(variable):
            raise ImproperlyConfigured(f'{variable} must be configured.')

    SUPABASE_URL = os.environ['SUPABASE_URL'].rstrip('/')

    SUPABASE_STORAGE_OPTIONS = {
        'endpoint_url': os.environ['SUPABASE_S3_ENDPOINT'],
        'region_name': os.environ['SUPABASE_S3_REGION'],
        'access_key': os.environ['SUPABASE_S3_ACCESS_KEY'],
        'secret_key': os.environ['SUPABASE_S3_SECRET_KEY'],
        'addressing_style': 'path',
        'signature_version': 's3v4',
        'default_acl': None,
        'file_overwrite': False,
        'querystring_auth': False,
    }

    STORAGES['default'] = {
        'BACKEND': 'config.storage_backends.PublicCloudStorage',
        'OPTIONS': {
            **SUPABASE_STORAGE_OPTIONS,
            'bucket_name': os.environ['SUPABASE_PUBLIC_BUCKET'],
        },
    }

    STORAGES['private'] = {
        'BACKEND': 'config.storage_backends.PrivateCloudStorage',
        'OPTIONS': {
            **SUPABASE_STORAGE_OPTIONS,
            'bucket_name': os.environ['SUPABASE_PRIVATE_BUCKET'],
        },
    }

else:

    STORAGES['private'] = {
        'BACKEND': 'django.core.files.storage.FileSystemStorage',
        'OPTIONS': {
            'location': PRIVATE_MEDIA_ROOT,
            'base_url': PRIVATE_MEDIA_URL,
        },
    }


# ==================================================
# Email Configuration
# ==================================================

MAILERS = {
    'default': {
        'BACKEND': (
            'django.core.mail.backends.console.EmailBackend'
            if DEBUG
            else 'django.core.mail.backends.smtp.EmailBackend'
        ),
    },
}


# ==================================================
# Authentication
# ==================================================

AUTH_USER_MODEL = 'accounts.User'

LOGIN_URL = 'login'

LOGIN_REDIRECT_URL = 'dashboard'

LOGOUT_REDIRECT_URL = 'login'


# ==================================================
# Attendance Configuration
# ==================================================

ATTENDANCE_QR_INTERVAL = 30

ATTENDANCE_REQUIRE_QR = False

LUNCH_START_TIME = '13:00'

LUNCH_END_TIME = '14:00'


# ==================================================
# Session Security
# ==================================================

SESSION_COOKIE_AGE = 43200

SESSION_SAVE_EVERY_REQUEST = False

SESSION_EXPIRE_AT_BROWSER_CLOSE = True

SESSION_COOKIE_HTTPONLY = True

SESSION_COOKIE_SAMESITE = 'Lax'

SESSION_COOKIE_SECURE = not DEBUG


# ==================================================
# CSRF Security
# ==================================================

CSRF_COOKIE_SAMESITE = 'Lax'

CSRF_COOKIE_SECURE = not DEBUG

CSRF_TRUSTED_ORIGINS = env_list(
    'CSRF_TRUSTED_ORIGINS'
)


# ==================================================
# HTTP Security
# ==================================================

SECURE_CONTENT_TYPE_NOSNIFF = True

X_FRAME_OPTIONS = 'DENY'

SECURE_REFERRER_POLICY = 'strict-origin-when-cross-origin'

SECURE_SSL_REDIRECT = not DEBUG

SECURE_HSTS_SECONDS = 31536000 if not DEBUG else 0

SECURE_HSTS_INCLUDE_SUBDOMAINS = False

SECURE_HSTS_PRELOAD = False


# Enable only when the production reverse proxy
# securely controls the forwarded protocol header.

if env_bool('SECURE_PROXY_SSL_HEADER_ENABLED'):

    SECURE_PROXY_SSL_HEADER = (
        'HTTP_X_FORWARDED_PROTO',
        'https',
    )


# ==================================================
# CORS Configuration
# ==================================================

CORS_ALLOWED_ORIGINS = env_list(
    'CORS_ALLOWED_ORIGINS'
)

CORS_ALLOW_CREDENTIALS = True

CORS_ALLOW_ALL_ORIGINS = False


# ==================================================
# Django REST Framework
# ==================================================

REST_FRAMEWORK = {

    'DEFAULT_AUTHENTICATION_CLASSES': [

        'rest_framework.authentication.SessionAuthentication',

    ],

    'DEFAULT_PERMISSION_CLASSES': [

        'rest_framework.permissions.IsAuthenticated',

    ],

    'DEFAULT_PAGINATION_CLASS': (
        'rest_framework.pagination.PageNumberPagination'
    ),

    'PAGE_SIZE': 10,

}
# ==================================================
# Authentication Backends
# ==================================================

AUTHENTICATION_BACKENDS = [

    'axes.backends.AxesStandaloneBackend',

    'django.contrib.auth.backends.ModelBackend',

]


# ==================================================
# Login Security - Django Axes
# ==================================================

AXES_ENABLED = True

AXES_FAILURE_LIMIT = 5

AXES_COOLOFF_TIME = timedelta(minutes=15)

AXES_LOCK_OUT_AT_FAILURE = True

AXES_RESET_ON_SUCCESS = True

AXES_RESET_COOL_OFF_ON_FAILURE = False

AXES_LOCKOUT_PARAMETERS = [
    ['username', 'ip_address'],
]

AXES_HANDLER = 'axes.handlers.database.AxesDatabaseHandler'

AXES_HTTP_RESPONSE_CODE = 429

AXES_ENABLE_RETRY_AFTER_HEADER = True

AXES_LOCKOUT_CALLABLE = 'accounts.security.login_lockout'

AXES_VERBOSE = False
