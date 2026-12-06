"""Dede settings with the Myriad environment and deployment boundaries."""

import hashlib
import os
from pathlib import Path

import dj_database_url
from dotenv import load_dotenv
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")
load_dotenv(BASE_DIR / "local.env")


def env_bool(name, default=False):
    return os.getenv(name, str(default)).strip().lower() in {"true", "1", "yes", "on"}


def env_list(name, default=""):
    return [value.strip() for value in os.getenv(name, default).split(",") if value.strip()]


ENVIRONMENT = os.getenv("DJANGO_ENV", "production" if os.getenv("RENDER") else "development")
if ENVIRONMENT not in {"development", "production"}:
    raise ImproperlyConfigured("DJANGO_ENV must be development or production.")
if os.getenv("RENDER") and ENVIRONMENT != "production":
    raise ImproperlyConfigured("Render deployments must use DJANGO_ENV=production.")

PRODUCTION = ENVIRONMENT == "production"
DEBUG = not PRODUCTION

SECRET_KEY = os.getenv("SECRET_KEY", "")
if PRODUCTION and (
    len(SECRET_KEY) < 32
    or len(set(SECRET_KEY)) < 5
    or SECRET_KEY.startswith("django-insecure-")
):
    raise ImproperlyConfigured("Production requires a unique random SECRET_KEY of at least 32 characters.")
if PRODUCTION:
    SECRET_KEY = hashlib.sha256(SECRET_KEY.encode()).hexdigest()
SECRET_KEY = SECRET_KEY or "local-development-only-do-not-use-on-a-public-server"

ALLOWED_HOSTS = env_list("ALLOWED_HOSTS", "localhost,127.0.0.1,[::1]" if DEBUG else "")
if os.getenv("RENDER_EXTERNAL_HOSTNAME"):
    ALLOWED_HOSTS.append(os.environ["RENDER_EXTERNAL_HOSTNAME"])
if PRODUCTION and (not ALLOWED_HOSTS or "*" in ALLOWED_HOSTS or ".onrender.com" in ALLOWED_HOSTS):
    raise ImproperlyConfigured("Set exact ALLOWED_HOSTS in production.")

CSRF_TRUSTED_ORIGINS = env_list("CSRF_TRUSTED_ORIGINS")
if os.getenv("RENDER_EXTERNAL_HOSTNAME"):
    CSRF_TRUSTED_ORIGINS.append("https://" + os.environ["RENDER_EXTERNAL_HOSTNAME"])

INSTALLED_APPS = [
    "unfold",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "anymail",
    "pyuploadcare.dj",
    "inquiries",
    "notifications",
    "travel",
    "website",
]

UNFOLD = {
    "SITE_TITLE": "Dede Expeditions Admin",
    "SITE_HEADER": "Dede Expeditions",
    "SITE_SUBHEADER": "Travel operations",
    "SITE_URL": "/",
    "SITE_SYMBOL": "travel_explore",
    "SHOW_LANGUAGES": False,
}

# The SDK requires non-empty values during app import. These placeholders are
# intentionally unusable and are replaced by real environment secrets in production.
UPLOADCARE_PUBLIC_KEY = os.getenv("UPLOADCARE_PUBLIC_KEY") or "local-development-placeholder"
UPLOADCARE_SECRET_KEY = os.getenv("UPLOADCARE_SECRET_KEY") or "local-development-placeholder"
if PRODUCTION and (
    UPLOADCARE_PUBLIC_KEY == "local-development-placeholder"
    or UPLOADCARE_SECRET_KEY == "local-development-placeholder"
):
    raise ImproperlyConfigured("Production requires UPLOADCARE_PUBLIC_KEY and UPLOADCARE_SECRET_KEY.")
UPLOADCARE = {
    "pub_key": UPLOADCARE_PUBLIC_KEY,
    "secret": UPLOADCARE_SECRET_KEY,
}

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "website.context_processors.navigation",
            ]
        },
    }
]

database_url = os.getenv("DATABASE_URL")
if PRODUCTION and not database_url:
    raise ImproperlyConfigured("Production requires DATABASE_URL.")
DATABASES = {
    "default": dj_database_url.parse(
        database_url or f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
        conn_max_age=0 if os.getenv("DATABASE_URL", "").endswith(":6543/postgres") else 60,
        conn_health_checks=True,
        ssl_require=PRODUCTION,
    )
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en"
TIME_ZONE = "Africa/Nairobi"
USE_I18N = True
USE_TZ = True
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"] if (BASE_DIR / "static").exists() else []
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
}

SECURE_SSL_REDIRECT = PRODUCTION
SECURE_REDIRECT_EXEMPT = [r"^health/$", r"^ready/$"]
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https") if os.getenv("RENDER") else None
SESSION_COOKIE_SECURE = PRODUCTION
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SECURE = PRODUCTION
SECURE_HSTS_SECONDS = 31536000 if PRODUCTION else 0
SECURE_HSTS_INCLUDE_SUBDOMAINS = PRODUCTION
SECURE_HSTS_PRELOAD = PRODUCTION
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"
DATA_UPLOAD_MAX_MEMORY_SIZE = 65536
DATA_UPLOAD_MAX_NUMBER_FIELDS = 100

EMAIL_PROVIDER = os.getenv("EMAIL_PROVIDER", "resend" if PRODUCTION else "console")
EMAIL_BACKENDS = {
    "console": "django.core.mail.backends.console.EmailBackend",
    "smtp": "django.core.mail.backends.smtp.EmailBackend",
    "resend": "anymail.backends.resend.EmailBackend",
}
if EMAIL_PROVIDER not in EMAIL_BACKENDS or (PRODUCTION and EMAIL_PROVIDER == "console"):
    raise ImproperlyConfigured("Choose EMAIL_PROVIDER=console locally or resend/smtp in production.")
EMAIL_BACKEND = EMAIL_BACKENDS[EMAIL_PROVIDER]
ANYMAIL = {"RESEND_API_KEY": os.getenv("RESEND_API_KEY", ""), "REQUESTS_TIMEOUT": 15}
EMAIL_HOST = os.getenv("EMAIL_HOST", "")
EMAIL_PORT = int(os.getenv("EMAIL_PORT", "587"))
EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = env_bool("EMAIL_USE_TLS", True)
EMAIL_USE_SSL = env_bool("EMAIL_USE_SSL")
EMAIL_TIMEOUT = 15
if EMAIL_USE_TLS and EMAIL_USE_SSL:
    raise ImproperlyConfigured("Choose EMAIL_USE_TLS or EMAIL_USE_SSL, not both.")
DEFAULT_FROM_EMAIL = os.getenv("DEFAULT_FROM_EMAIL", "Dede Expeditions <noreply@localhost>")
ENQUIRY_TEAM_EMAIL = os.getenv("ENQUIRY_TEAM_EMAIL", "team@localhost")
if PRODUCTION:
    if not os.getenv("DEFAULT_FROM_EMAIL") or not os.getenv("ENQUIRY_TEAM_EMAIL"):
        raise ImproperlyConfigured("Set verified DEFAULT_FROM_EMAIL and ENQUIRY_TEAM_EMAIL.")
    if EMAIL_PROVIDER == "resend" and not ANYMAIL["RESEND_API_KEY"]:
        raise ImproperlyConfigured("Set RESEND_API_KEY.")
    if EMAIL_PROVIDER == "smtp" and not all([EMAIL_HOST, EMAIL_HOST_USER, EMAIL_HOST_PASSWORD]):
        raise ImproperlyConfigured("Set SMTP host, username and password.")

ENQUIRY_IP_LIMIT = int(os.getenv("ENQUIRY_IP_LIMIT", "20"))
ENQUIRY_EMAIL_LIMIT = int(os.getenv("ENQUIRY_EMAIL_LIMIT", "5"))
TRUSTED_CLIENT_IP_HEADER = os.getenv("TRUSTED_CLIENT_IP_HEADER", "")
INTERNAL_WORKER_TOKEN = os.getenv("INTERNAL_WORKER_TOKEN", "")
CLOUDFLARE_EMAIL_WORKER_URL = os.getenv("CLOUDFLARE_EMAIL_WORKER_URL", "")
CLOUDFLARE_WORKER_TOKEN = os.getenv("CLOUDFLARE_WORKER_TOKEN", "")
OUTBOX_MAX_ATTEMPTS = 6
OUTBOX_LEASE_SECONDS = 300

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": "INFO"},
}
