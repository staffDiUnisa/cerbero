"""Authenticate against Active Directory with an LDAP bind."""

from __future__ import annotations

import logging

from django.contrib.auth import get_user_model
from django.contrib.auth.backends import BaseBackend
from django.contrib.auth.models import Group

from cerbero.audit.services import record
from cerbero.directory.client import Directory
from cerbero.directory.errors import BindStatus, DirectoryUnavailable

from .roles import roles_for_groups

log = logging.getLogger(__name__)
ROLE_GROUP_PREFIX = "role:"


def normalize_username(raw: str) -> str:
    raw = raw.strip()
    if "\\" in raw:
        raw = raw.split("\\", 1)[1]
    if "@" in raw:
        raw = raw.split("@", 1)[0]
    return raw.lower()


class DirectoryBackend(BaseBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        if not username or not password:
            return None
        username = normalize_username(username)
        directory = Directory()
        try:
            status = directory.check_password(username, password)
        except DirectoryUnavailable:
            log.warning("directory unavailable during login")
            record(
                "login",
                "failure",
                request=request,
                actor_username=username,
                detail="directory unavailable",
            )
            return None
        if request is not None:
            request.directory_bind_status = status
        if status is not BindStatus.OK:
            record(
                "login",
                "failure",
                request=request,
                actor_username=username,
                detail=f"bind status {status.value}",
            )
            return None

        entry = directory.find_user(username)
        if entry is None:
            record(
                "login",
                "failure",
                request=request,
                actor_username=username,
                detail="user not found after bind",
            )
            return None

        user_model = get_user_model()
        user, _ = user_model.objects.get_or_create(username=entry.username.lower())
        user.first_name, user.last_name, user.email = entry.given_name, entry.surname, entry.mail
        user.set_unusable_password()  # directory users never get a local password
        user.save()
        self._sync_roles(user, roles_for_groups(entry.groups))
        record("login", "success", request=request, actor=user, target_dn=entry.dn)
        return user

    def get_user(self, user_id):
        user_model = get_user_model()
        try:
            return user_model.objects.get(pk=user_id)
        except user_model.DoesNotExist:
            return None

    @staticmethod
    def _sync_roles(user, roles: set[str]) -> None:
        wanted = [Group.objects.get_or_create(name=ROLE_GROUP_PREFIX + r)[0] for r in roles]
        others = user.groups.filter(name__startswith=ROLE_GROUP_PREFIX).exclude(
            pk__in=[g.pk for g in wanted]
        )
        user.groups.remove(*others)
        user.groups.add(*wanted)
