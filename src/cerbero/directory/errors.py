"""Directory errors and AD bind sub-codes.

AD (and Samba, verified on 4.23) reports why a bind failed in the diagnostic
message, e.g. ``... AcceptSecurityContext error, data 773, v1db1``. Code 773
(password must be changed) is returned only when the password was correct.
"""

from __future__ import annotations

import enum
import re


class DirectoryError(Exception):
    """Base class for directory failures."""


class DirectoryUnavailable(DirectoryError):
    """The directory cannot be reached (network, TLS, timeout)."""


class DirectoryWriteRefused(DirectoryError):
    """A write was blocked by the guard. Never catch this to retry elsewhere."""


class BindStatus(enum.StrEnum):
    OK = "ok"
    INVALID_CREDENTIALS = "52e"
    MUST_CHANGE_PASSWORD = "773"  # noqa: S105 (AD sub-code, not a password)
    PASSWORD_EXPIRED = "532"  # noqa: S105
    ACCOUNT_DISABLED = "533"
    ACCOUNT_EXPIRED = "701"
    ACCOUNT_LOCKED = "775"
    NOT_PERMITTED_NOW = "530"
    UNKNOWN = "unknown"


_DATA_RE = re.compile(r"data ([0-9a-f]{3}),", re.IGNORECASE)


def parse_bind_failure(info: str | None) -> BindStatus:
    if not info:
        return BindStatus.UNKNOWN
    match = _DATA_RE.search(info)
    if not match:
        return BindStatus.UNKNOWN
    try:
        return BindStatus(match.group(1).lower())
    except ValueError:
        return BindStatus.UNKNOWN
