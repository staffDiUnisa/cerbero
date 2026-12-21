import os
import socket
from urllib.parse import urlparse

import pytest
from django.conf import settings


def _samba_reachable() -> bool:
    uri = urlparse(settings.CERBERO_LDAP["URI"])
    try:
        with socket.create_connection((uri.hostname, uri.port or 636), timeout=1):
            return True
    except OSError:
        return False


def pytest_collection_modifyitems(config, items):
    """Skip Samba tests when the DC is down, unless CI demands it (CERBERO_REQUIRE_SAMBA=1)."""
    samba_items = [item for item in items if "samba" in item.keywords]
    if not samba_items or _samba_reachable():
        return
    if os.environ.get("CERBERO_REQUIRE_SAMBA") == "1":
        raise pytest.UsageError("Samba AD DC not reachable: run `mise run dev:up`.")
    skip = pytest.mark.skip(reason="Samba AD DC not running (mise run dev:up)")
    for item in samba_items:
        item.add_marker(skip)
