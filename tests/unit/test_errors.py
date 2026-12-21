import pytest

from cerbero.directory.errors import BindStatus, parse_bind_failure

AD = "80090308: LdapErr: DSID-0C0903A9, comment: AcceptSecurityContext error, data {}, v1db1"


@pytest.mark.parametrize(
    ("info", "status"),
    [
        (
            AD.format("52e"),
            BindStatus.INVALID_CREDENTIALS,
        ),
        (
            AD.format("773"),
            BindStatus.MUST_CHANGE_PASSWORD,
        ),
        ("... data 533, v1db1", BindStatus.ACCOUNT_DISABLED),
        ("... data 999, v1db1", BindStatus.UNKNOWN),
        ("", BindStatus.UNKNOWN),
        (None, BindStatus.UNKNOWN),
    ],
)
def test_parse_bind_failure(info, status):
    assert parse_bind_failure(info) is status
