"""Against the Samba AD DC of compose.dev.yaml (fake domain csedu-dev.internal)."""

import os

import ldap
import pytest
from django.conf import settings

from cerbero.directory.client import Directory
from cerbero.directory.errors import BindStatus, DirectoryWriteRefused

pytestmark = pytest.mark.samba
SEED_PASSWORD = os.environ.get("SAMBA_SEED_PASSWORD", "Seed-dev-only-0")
BASE = settings.CERBERO_LDAP["BASE_DN"]


@pytest.fixture
def directory():
    config = dict(settings.CERBERO_LDAP)
    config["BIND_DN"] = config["BIND_DN"] or f"svc-cerbero@{config['UPN_SUFFIX']}"
    config["BIND_PASSWORD"] = config["BIND_PASSWORD"] or os.environ.get(
        "CERBERO_LDAP_BIND_PASSWORD", "Service-dev-only-0"
    )
    return Directory(config)


def test_bind_ok(directory):
    assert directory.check_password("docente.demo", SEED_PASSWORD) is BindStatus.OK


def test_bind_wrong_password(directory):
    assert directory.check_password("docente.demo", "wrong") is BindStatus.INVALID_CREDENTIALS


def test_disabled_account(directory):
    # A legacy teaching account is created disabled by the seed (index 9 of the list).
    with directory.service_connection() as conn:
        found = conn.search_s(
            f"OU=PersonaleDocente,{BASE}",
            ldap.SCOPE_ONELEVEL,
            "(userAccountControl:1.2.840.113556.1.4.803:=2)",
            ["sAMAccountName"],
        )
    sam = next(a["sAMAccountName"][0].decode() for dn, a in found if dn)
    assert directory.check_password(sam, SEED_PASSWORD) is BindStatus.ACCOUNT_DISABLED


def test_nested_groups_give_roles(directory):
    user = directory.find_user("docente.demo")
    assert user is not None
    assert {"GG-Docenti", "GG-Ricerca", "GG-Didattica", "docente"} <= user.groups


def test_exam_account_upper_case(directory):
    assert directory.find_user("user107") is not None  # sAMAccountName is USER107


def test_guard_blocks_write_outside_managed_subtree(directory):
    directory.config["WRITE_ENABLED"] = True
    target = directory.find_user("admin.tecnico")
    assert target is not None
    with pytest.raises(DirectoryWriteRefused):
        directory.modify(target.dn, [(ldap.MOD_REPLACE, "description", [b"pwned"])])


def test_service_account_cannot_write_outside_even_without_guard(directory):
    """Second layer: rights are delegated only on OU=Cerbero, like in production."""
    target = directory.find_user("admin.tecnico")
    with directory.service_connection() as conn, pytest.raises(ldap.INSUFFICIENT_ACCESS):
        conn.modify_s(target.dn, [(ldap.MOD_REPLACE, "description", [b"pwned"])])


def test_must_change_password_773_then_reset(directory):
    directory.config["WRITE_ENABLED"] = True
    user = directory.find_user("studente.demo")
    directory.modify(user.dn, [(ldap.MOD_REPLACE, "pwdLastSet", [b"0"])])
    try:
        assert directory.check_password("studente.demo", SEED_PASSWORD) is (
            BindStatus.MUST_CHANGE_PASSWORD
        )
        assert directory.check_password("studente.demo", "wrong") is (
            BindStatus.INVALID_CREDENTIALS
        )
    finally:
        new = f'"{SEED_PASSWORD}"'.encode("utf-16-le")
        directory.modify(user.dn, [(ldap.MOD_REPLACE, "unicodePwd", [new])])
    assert directory.check_password("studente.demo", SEED_PASSWORD) is BindStatus.OK
