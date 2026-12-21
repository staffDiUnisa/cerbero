"""Local development on falco: services from compose.dev.yaml, values from mise.local.toml."""

from django.core.exceptions import ImproperlyConfigured

from .base import *

DEBUG = True

# Development must never write to a real directory.
if CERBERO_LDAP["WRITE_ENABLED"] and not CERBERO_LDAP["BASE_DN"].lower().endswith("dc=internal"):
    raise ImproperlyConfigured(
        "LDAP writes in development are allowed only on test domains (*.internal)."
    )
