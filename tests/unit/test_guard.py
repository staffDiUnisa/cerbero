import pytest

from cerbero.directory.errors import DirectoryWriteRefused
from cerbero.directory.guard import assert_writable, is_within

MANAGED = "OU=Cerbero,DC=csedu-dev,DC=internal"


@pytest.mark.parametrize(
    ("dn", "expected"),
    [
        ("CN=a,OU=Docenti,OU=Cerbero,DC=csedu-dev,DC=internal", True),
        ("cn=a,ou=docenti,ou=CERBERO,dc=CSEDU-DEV,dc=internal", True),
        ("OU=Cerbero,DC=csedu-dev,DC=internal", False),  # the root itself is not writable
        ("CN=a,OU=studenti,DC=csedu-dev,DC=internal", False),
        ("CN=Domain Admins,CN=Users,DC=csedu-dev,DC=internal", False),
        ("CN=a,OU=Cerbero,DC=evil,DC=csedu-dev,DC=internal", False),
        ("CN=x,OU=Cerbero-old,DC=csedu-dev,DC=internal", False),
    ],
)
def test_is_within(dn, expected):
    assert is_within(dn, MANAGED) is expected


def test_refuses_when_writes_disabled():
    with pytest.raises(DirectoryWriteRefused, match="disabled"):
        assert_writable(
            "CN=a,OU=Cerbero,DC=csedu-dev,DC=internal", managed_base_dn=MANAGED, write_enabled=False
        )


def test_refuses_outside_managed_subtree():
    with pytest.raises(DirectoryWriteRefused, match="outside"):
        assert_writable(
            "CN=a,OU=studenti,DC=csedu-dev,DC=internal", managed_base_dn=MANAGED, write_enabled=True
        )


def test_refuses_malformed_dn():
    with pytest.raises(DirectoryWriteRefused):
        assert_writable("not a dn,,", managed_base_dn=MANAGED, write_enabled=True)


def test_allows_inside_managed_subtree():
    assert_writable(
        "CN=a,OU=Docenti,OU=Cerbero,DC=csedu-dev,DC=internal",
        managed_base_dn=MANAGED,
        write_enabled=True,
    )
