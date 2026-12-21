from __future__ import annotations

from django.conf import settings


def roles_for_groups(groups: frozenset[str]) -> set[str]:
    """Cerbero roles derived from directory groups. Every account is at least 'utente'."""
    mapping = settings.CERBERO_ROLE_GROUPS
    roles = {"utente"}
    roles.update(role for role, group in mapping.items() if group in groups)
    if "amministratore" in roles:
        roles.add("operatore")
    return roles
