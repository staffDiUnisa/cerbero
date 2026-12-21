from django.contrib import messages
from django.contrib.auth import views as auth_views
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils.translation import gettext as _

from cerbero.directory.errors import BindStatus

from .backends import ROLE_GROUP_PREFIX

_BIND_MESSAGES = {
    BindStatus.MUST_CHANGE_PASSWORD: _("La password è corretta ma va cambiata."),
    BindStatus.ACCOUNT_DISABLED: _("L'account è disattivato."),
    BindStatus.ACCOUNT_EXPIRED: _("L'account è scaduto."),
    BindStatus.ACCOUNT_LOCKED: _("L'account è bloccato."),
}


class LoginView(auth_views.LoginView):
    template_name = "accounts/login.html"

    def form_invalid(self, form):
        status = getattr(self.request, "directory_bind_status", None)
        if status in _BIND_MESSAGES:
            messages.warning(self.request, _BIND_MESSAGES[status])
        return super().form_invalid(form)


@login_required
def home(request):
    roles = sorted(
        g.name.removeprefix(ROLE_GROUP_PREFIX)
        for g in request.user.groups.filter(name__startswith=ROLE_GROUP_PREFIX)
    )
    return render(request, "accounts/home.html", {"roles": roles})
