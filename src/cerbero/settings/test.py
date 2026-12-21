"""pytest and CI: Samba AD DC of compose.dev.yaml, never a real domain."""

import os

from django.core.exceptions import ImproperlyConfigured

# Safe defaults so that unit tests run without any configuration.
_TEST_DEFAULTS = {
    "DJANGO_SECRET_KEY": "test-only-not-a-secret",
    "POSTGRES_PASSWORD": "cerbero-dev",
    "POSTGRES_PORT": "55432",
    "CERBERO_LDAP_URI": "ldaps://127.0.0.1:50636",
    "CERBERO_LDAP_BASE_DN": "DC=csedu-dev,DC=internal",
    "CERBERO_LDAP_MANAGED_BASE_DN": "OU=Cerbero,DC=csedu-dev,DC=internal",
    "CERBERO_LDAP_UPN_SUFFIX": "csedu-dev.internal",
    "CERBERO_LDAP_CA_CERT_FILE": ".dev/samba/ca.pem",
}
for _key, _value in _TEST_DEFAULTS.items():
    os.environ.setdefault(_key, _value)

from .base import *  # noqa: E402

if not CERBERO_LDAP["BASE_DN"].lower().endswith("dc=internal"):
    raise ImproperlyConfigured("Tests run only against test domains (*.internal).")

PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]  # speed, tests only
STORAGES["staticfiles"] = {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"}
WHITENOISE_AUTOREFRESH = True
MAILERS = {"default": {"BACKEND": "django.core.mail.backends.locmem.EmailBackend"}}
CELERY_TASK_ALWAYS_EAGER = True
