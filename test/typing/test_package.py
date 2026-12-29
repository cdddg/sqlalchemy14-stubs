"""The installed package has the right name and contains all stubs."""

from importlib.metadata import distribution
from importlib.metadata import PackageNotFoundError
from pathlib import Path

import pytest

from checkers import STUBS

NAME = "sqlalchemy14-stubs"


def test_all_stubs_are_installed():
    files = distribution(NAME).files
    assert files is not None
    installed = {str(f) for f in files if f.suffix == ".pyi"}
    root = STUBS.parent
    expected = {str(f.relative_to(root)) for f in STUBS.rglob("*.pyi")}
    assert expected
    assert installed == expected


def test_license_is_installed():
    files = distribution(NAME).files
    assert files is not None
    licenses = [f for f in files if f.name == "LICENSE"]
    assert len(licenses) == 1
    text = Path(str(licenses[0].locate())).read_text()
    assert "SQLAlchemy authors and contributors" in text


@pytest.mark.parametrize("name", ["sqlalchemy2-stubs", "sqlalchemy-stubs"])
def test_no_other_stubs(name):
    # they use the same directory
    with pytest.raises(PackageNotFoundError):
        distribution(name)
