"""Write guard: the single check every directory write must pass.

A write is allowed only when writes are enabled (CERBERO_LDAP_WRITE_ENABLED)
and the target DN lies inside the managed subtree (CERBERO_LDAP_MANAGED_BASE_DN,
e.g. OU=Cerbero,...). Everything outside it, privileged accounts and builtin
groups included, is read-only for Cerbero by construction.
"""

from __future__ import annotations

import ldap.dn

from .errors import DirectoryWriteRefused


def _normalize(dn: str) -> list[tuple[str, str]]:
    try:
        rdns = ldap.dn.str2dn(dn)
    except ldap.DECODING_ERROR as exc:
        raise DirectoryWriteRefused(f"Malformed DN: {dn!r}") from exc
    return [(attr.lower(), value.lower()) for rdn in rdns for attr, value, _ in rdn]


def is_within(dn: str, base_dn: str) -> bool:
    target, base = _normalize(dn), _normalize(base_dn)
    return len(target) > len(base) and target[-len(base) :] == base


def assert_writable(dn: str, *, managed_base_dn: str, write_enabled: bool) -> None:
    if not write_enabled:
        raise DirectoryWriteRefused("Directory writes are disabled (read-only mode).")
    if not managed_base_dn:
        raise DirectoryWriteRefused("No managed subtree configured.")
    if not is_within(dn, managed_base_dn):
        raise DirectoryWriteRefused(f"{dn!r} is outside the managed subtree {managed_base_dn!r}.")
