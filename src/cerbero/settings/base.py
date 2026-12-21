"""Settings shared by every environment. Environment files: dev, test, prod."""

from pathlib import Path

from django.utils.translation import gettext_lazy as _

from cerbero.env import env, env_bool, env_list

BASE_DIR = Path(__file__).resolve().parent.parent  # src/cerbero

SECRET_KEY = env("DJANGO_SECRET_KEY")
DEBUG = False
ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1")

INSTALLED_APPS = [
    # theme first: its static files and templates override bootstrap_italia_template
    "cerbero.theme",
    "bootstrap_italia_template",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "cerbero.directory",
    "cerbero.accounts",
    "cerbero.account_requests",
    "cerbero.lifecycle",
    "cerbero.exams",
    "cerbero.resources",
    "cerbero.migration",
    "cerbero.audit",
    "cerbero.notifications",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "cerbero.urls"
WSGI_APPLICATION = "cerbero.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.template.context_processors.i18n",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "HOST": env("POSTGRES_HOST", "localhost"),
        "PORT": env("POSTGRES_PORT", "5432"),
        "NAME": env("POSTGRES_DB", "cerbero"),
        "USER": env("POSTGRES_USER", "cerbero"),
        "PASSWORD": env("POSTGRES_PASSWORD"),
        "CONN_MAX_AGE": 60,
    }
}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

AUTHENTICATION_BACKENDS = [
    "cerbero.accounts.backends.DirectoryBackend",
    # Local accounts: only the emergency superuser, created from the command line.
    "django.contrib.auth.backends.ModelBackend",
]
LOGIN_URL = "accounts:login"
LOGIN_REDIRECT_URL = "accounts:home"
LOGOUT_REDIRECT_URL = "accounts:login"

LANGUAGE_CODE = "it"
LANGUAGES = [("it", _("Italiano")), ("en", _("English"))]
LOCALE_PATHS = [BASE_DIR / "locale"]
TIME_ZONE = "Europe/Rome"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = Path(env("DJANGO_STATIC_ROOT", str(BASE_DIR.parent.parent / "var" / "static")))
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    # Not the Manifest variant: design-django-theme resolves the "fonts" directory through
    # {% static %}, which a hashed manifest cannot do.
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedStaticFilesStorage"},
}
DJANGO_BOOTSTRAP_ITALIA_USE_CDN = False  # never load assets from third-party CDNs

SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_AGE = 60 * 60 * 8
CSRF_COOKIE_HTTPONLY = True
X_FRAME_OPTIONS = "DENY"

# --- Celery (broker: Valkey) -------------------------------------------------------------
CELERY_BROKER_URL = env("CELERY_BROKER_URL", "redis://localhost:6379/0")
CELERY_RESULT_BACKEND = env("CELERY_RESULT_BACKEND", CELERY_BROKER_URL)
CELERY_TIMEZONE = TIME_ZONE
CELERY_TASK_ACKS_LATE = True

# --- Mail (dev/staging: Mailpit; production: DI mailer). Django 6.1 MAILERS API. ----------
MAILERS = {
    "default": {
        "BACKEND": "django.core.mail.backends.smtp.EmailBackend",
        "OPTIONS": {
            "host": env("EMAIL_HOST", "localhost"),
            "port": int(env("EMAIL_PORT", "25")),
            "username": env("EMAIL_HOST_USER", ""),
            "password": env("EMAIL_HOST_PASSWORD", ""),
            "use_tls": env_bool("EMAIL_USE_TLS", False),
            "timeout": 10,
        },
    }
}
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", "Cerbero <cerbero@localhost>")

# --- Directory (Active Directory over LDAPS) ---------------------------------------------
# Nothing csedu-specific is hard-coded: every environment sets its own domain.
CERBERO_LDAP = {
    "URI": env("CERBERO_LDAP_URI"),  # must be ldaps://
    "BASE_DN": env("CERBERO_LDAP_BASE_DN"),
    # The only subtree Cerbero may ever write to.
    "MANAGED_BASE_DN": env("CERBERO_LDAP_MANAGED_BASE_DN"),
    "UPN_SUFFIX": env("CERBERO_LDAP_UPN_SUFFIX"),
    "BIND_DN": env("CERBERO_LDAP_BIND_DN", ""),
    "BIND_PASSWORD": env("CERBERO_LDAP_BIND_PASSWORD", ""),
    "CA_CERT_FILE": env("CERBERO_LDAP_CA_CERT_FILE", ""),
    "TIMEOUT": int(env("CERBERO_LDAP_TIMEOUT", "5")),
    # Off by default: production starts with weeks of read-only operation.
    "WRITE_ENABLED": env_bool("CERBERO_LDAP_WRITE_ENABLED", False),
}
# Roles come from directory groups (nested membership included), never assigned by hand.
CERBERO_ROLE_GROUPS = {
    "referente": env("CERBERO_GROUP_REFERENTE", "GG-Ricerca"),
    "operatore": env("CERBERO_GROUP_OPERATORE", "GG-PersonaleTecnico"),
    "amministratore": env("CERBERO_GROUP_AMMINISTRATORE", "GG-Cerbero-Admin"),
}

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": env("DJANGO_LOG_LEVEL", "INFO")},
}
