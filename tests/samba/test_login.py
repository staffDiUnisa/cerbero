import os

import pytest
from django.urls import reverse

from cerbero.audit.models import AuditEvent

pytestmark = [pytest.mark.samba, pytest.mark.django_db]
SEED_PASSWORD = os.environ.get("SAMBA_SEED_PASSWORD", "Seed-dev-only-0")


@pytest.fixture(autouse=True)
def _service_account(settings):
    settings.CERBERO_LDAP = {
        **settings.CERBERO_LDAP,
        "BIND_DN": settings.CERBERO_LDAP["BIND_DN"]
        or f"svc-cerbero@{settings.CERBERO_LDAP['UPN_SUFFIX']}",
        "BIND_PASSWORD": settings.CERBERO_LDAP["BIND_PASSWORD"]
        or os.environ.get("CERBERO_LDAP_BIND_PASSWORD", "Service-dev-only-0"),
    }


def test_login_operator_gets_roles(client):
    response = client.post(
        reverse("accounts:login"), {"username": "admin.demo", "password": SEED_PASSWORD}
    )
    assert response.status_code == 302
    page = client.get(reverse("accounts:home"))
    assert b"amministratore" in page.content
    assert b"operatore" in page.content
    assert AuditEvent.objects.filter(action="login", outcome="success").count() == 1


def test_login_wrong_password_is_audited_without_password(client):
    response = client.post(
        reverse("accounts:login"), {"username": "docente.demo", "password": "Sbagliata-123"}
    )
    assert response.status_code == 200
    event = AuditEvent.objects.get(action="login")
    assert event.outcome == "failure"
    assert "Sbagliata-123" not in str(event.__dict__)
