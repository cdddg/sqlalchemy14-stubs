"""An IdentitySet without an argument needs no annotation."""

from typing import Any
from typing import List
from typing import Optional
from typing import TYPE_CHECKING

from sqlalchemy.util import IdentitySet
from typing_extensions import assert_type


def test_empty() -> None:
    items = IdentitySet()
    assert_type(items, "IdentitySet[Any]")
    items.add("a")
    items.add(1)
    assert "a" in items and 1 in items and 2 not in items
    nothing = IdentitySet(None)
    assert_type(nothing, "IdentitySet[Any]")
    assert None not in nothing


def test_values() -> None:
    items = IdentitySet(["a", "b"])
    assert_type(items, "IdentitySet[str]")
    assert items.pop() in ("a", "b")


def test_optional() -> None:
    def new(values: Optional[List[str]]) -> "IdentitySet[str]":
        items = IdentitySet(values)
        assert_type(items, "IdentitySet[str]")
        return items

    assert "a" in new(["a"])
    assert "a" not in new(None)


def test_annotation() -> None:
    items: "IdentitySet[int]" = IdentitySet()
    items.add(1)
    assert_type(items.pop(), int)


if TYPE_CHECKING:
    IdentitySet(["a"]).add(1)  # E
    IdentitySet(1)  # E
    IdentitySet().append(1)  # E
