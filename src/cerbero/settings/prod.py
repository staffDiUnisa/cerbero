"""Production (VM Proxmox): secrets come from /run/secrets via *_FILE variables."""

from django.core.exceptions import ImproperlyConfigured

from .base import *

DEBUG = False
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = env_bool("DJANGO_SECURE_SSL_REDIRECT", True)
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = int(env("DJANGO_HSTS_SECONDS", "31536000"))
SECURE_CONTENT_TYPE_NOSNIFF = True
CSRF_TRUSTED_ORIGINS = env_list("DJANGO_CSRF_TRUSTED_ORIGINS", "")

if not CERBERO_LDAP["URI"].startswith("ldaps://"):
    raise ImproperlyConfigured("Production talks to the directory over LDAPS only.")
