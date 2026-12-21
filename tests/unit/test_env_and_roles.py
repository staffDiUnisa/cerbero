import pytest
from django.core.exceptions import ImproperlyConfigured

from cerbero.accounts.backends import normalize_username
from cerbero.accounts.roles import roles_for_groups
from cerbero.env import env, env_bool


def test_env_file_wins(tmp_path, monkeypatch):
    secret = tmp_path / "secret"
    secret.write_text("from-file\n")
    monkeypatch.setenv("CERBERO_X", "from-env")
    monkeypatch.setenv("CERBERO_X_FILE", str(secret))
    assert env("CERBERO_X") == "from-file"


def test_env_missing_required(monkeypatch):
    monkeypatch.delenv("CERBERO_MISSING", raising=False)
    with pytest.raises(ImproperlyConfigured):
        env("CERBERO_MISSING")


def test_env_bool_rejects_garbage(monkeypatch):
    monkeypatch.setenv("CERBERO_FLAG", "maybe")
    with pytest.raises(ImproperlyConfigured):
        env_bool("CERBERO_FLAG")


@pytest.mark.parametrize("raw", ["M.Rossi", "CSEDUDEV\\m.rossi", "m.rossi@csedu-dev.internal"])
def test_normalize_username(raw):
    assert normalize_username(raw) == "m.rossi"


def test_roles():
    assert roles_for_groups(frozenset()) == {"utente"}
    assert roles_for_groups(frozenset({"GG-Ricerca"})) == {"utente", "referente"}
    assert roles_for_groups(frozenset({"GG-Cerbero-Admin"})) == {
        "utente",
        "operatore",
        "amministratore",
    }
