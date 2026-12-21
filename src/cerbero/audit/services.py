from __future__ import annotations

from typing import Any

from .models import AuditEvent


def client_ip(request) -> str | None:
    return request.META.get("REMOTE_ADDR") if request is not None else None


def record(
    action: str,
    outcome: str,
    *,
    request=None,
    actor=None,
    actor_username: str = "",
    target_dn: str = "",
    before: dict[str, Any] | None = None,
    after: dict[str, Any] | None = None,
    detail: str = "",
) -> AuditEvent:
    if actor is not None and getattr(actor, "is_authenticated", False):
        actor_username = actor_username or actor.get_username()
    else:
        actor = None
    return AuditEvent.objects.create(
        action=action,
        outcome=outcome,
        actor=actor,
        actor_username=actor_username[:64],
        target_dn=target_dn,
        ip_address=client_ip(request),
        before=before,
        after=after,
        detail=detail[:255],
    )
