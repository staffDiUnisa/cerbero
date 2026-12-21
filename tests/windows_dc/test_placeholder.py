"""Behaviour that only a real Windows DC can confirm (GPO, FGPP, Recycle Bin, ...).

Run by hand with `mise run test:windows` against the staging DC (or csedu read-only,
with the VPN up). Never in CI, never with write rights on the production domain.
"""

import pytest

pytestmark = pytest.mark.windows_dc


@pytest.mark.skip(reason="to be written with the first implementation draft")
def test_effective_gpo_unchanged_after_move():
    """Dry-run: effective GPOs before and after moving an account to a new OU."""
