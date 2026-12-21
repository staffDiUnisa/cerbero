"""LDAPS client for Active Directory. All directory access goes through here."""

from __future__ import annotations

import logging
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Any

import ldap
import ldap.filter
from django.conf import settings

from .errors import BindStatus, DirectoryUnavailable, parse_bind_failure
from .guard import assert_writable

log = logging.getLogger(__name__)

IN_CHAIN = "1.2.840.113556.1.4.1941"  # LDAP_MATCHING_RULE_IN_CHAIN (nested groups)
USER_ATTRS = ["sAMAccountName", "givenName", "sn", "mail", "userAccountControl", "accountExpires"]


@dataclass(frozen=True)
class DirectoryUser:
    dn: str
    username: str
    given_name: str = ""
    surname: str = ""
    mail: str = ""
    groups: frozenset[str] = field(default_factory=frozenset)  # sAMAccountName, nested included


def _first(entry: dict[str, list[bytes]], name: str) -> str:
    values = entry.get(name) or [b""]
    return values[0].decode("utf-8")


class Directory:
    def __init__(self, config: dict[str, Any] | None = None) -> None:
        self.config = config or settings.CERBERO_LDAP
        if not self.config["URI"].startswith("ldaps://"):
            raise DirectoryUnavailable("Only ldaps:// URIs are allowed.")

    # -- connections -------------------------------------------------------------------
    def _connect(self) -> ldap.ldapobject.LDAPObject:
        conn = ldap.initialize(self.config["URI"])
        conn.set_option(ldap.OPT_REFERRALS, 0)
        conn.set_option(ldap.OPT_PROTOCOL_VERSION, 3)
        conn.set_option(ldap.OPT_NETWORK_TIMEOUT, self.config["TIMEOUT"])
        conn.set_option(ldap.OPT_TIMEOUT, self.config["TIMEOUT"])
        conn.set_option(ldap.OPT_X_TLS_REQUIRE_CERT, ldap.OPT_X_TLS_DEMAND)
        if self.config["CA_CERT_FILE"]:
            conn.set_option(ldap.OPT_X_TLS_CACERTFILE, self.config["CA_CERT_FILE"])
        conn.set_option(ldap.OPT_X_TLS_NEWCTX, 0)
        return conn

    @contextmanager
    def service_connection(self) -> Iterator[ldap.ldapobject.LDAPObject]:
        """Connection bound as the service account (anonymous if none is configured)."""
        conn = self._connect()
        try:
            if self.config["BIND_DN"]:
                conn.simple_bind_s(self.config["BIND_DN"], self.config["BIND_PASSWORD"])
            yield conn
        except ldap.SERVER_DOWN as exc:
            raise DirectoryUnavailable(str(exc)) from exc
        finally:
            conn.unbind_s()

    # -- authentication ------------------------------------------------------------------
    def principal(self, username: str) -> str:
        return f"{username}@{self.config['UPN_SUFFIX']}"

    def check_password(self, username: str, password: str) -> BindStatus:
        """Bind as the user. The password is used once and never stored or logged."""
        if not username or not password:
            return BindStatus.INVALID_CREDENTIALS
        conn = self._connect()
        try:
            conn.simple_bind_s(self.principal(username), password)
            return BindStatus.OK
        except ldap.INVALID_CREDENTIALS as exc:
            info = exc.args[0].get("info") if exc.args and isinstance(exc.args[0], dict) else None
            return parse_bind_failure(info)
        except ldap.SERVER_DOWN as exc:
            raise DirectoryUnavailable(str(exc)) from exc
        finally:
            conn.unbind_s()

    # -- reads ---------------------------------------------------------------------------
    def find_user(self, username: str) -> DirectoryUser | None:
        flt = ldap.filter.filter_format(
            "(&(objectCategory=person)(objectClass=user)(sAMAccountName=%s))", [username]
        )
        with self.service_connection() as conn:
            found = [
                (dn, attrs)
                for dn, attrs in conn.search_s(
                    self.config["BASE_DN"], ldap.SCOPE_SUBTREE, flt, USER_ATTRS
                )
                if dn
            ]
            if len(found) != 1:
                return None
            dn, attrs = found[0]
            groups = self._groups_of(conn, dn)
        return DirectoryUser(
            dn=dn,
            username=_first(attrs, "sAMAccountName"),
            given_name=_first(attrs, "givenName"),
            surname=_first(attrs, "sn"),
            mail=_first(attrs, "mail"),
            groups=groups,
        )

    def _groups_of(self, conn: ldap.ldapobject.LDAPObject, user_dn: str) -> frozenset[str]:
        flt = ldap.filter.filter_format(f"(&(objectClass=group)(member:{IN_CHAIN}:=%s))", [user_dn])
        results = conn.search_s(self.config["BASE_DN"], ldap.SCOPE_SUBTREE, flt, ["sAMAccountName"])
        return frozenset(_first(attrs, "sAMAccountName") for dn, attrs in results if dn)

    # -- writes (guarded) ----------------------------------------------------------------
    def modify(self, dn: str, changes: Sequence[tuple[int, str, list[bytes] | None]]) -> None:
        """Apply an LDAP modify. Every write in Cerbero must go through a guarded method."""
        assert_writable(
            dn,
            managed_base_dn=self.config["MANAGED_BASE_DN"],
            write_enabled=self.config["WRITE_ENABLED"],
        )
        with self.service_connection() as conn:
            conn.modify_s(dn, list(changes))
        log.info("directory modify on %s: %s", dn, [(op, attr) for op, attr, _ in changes])
