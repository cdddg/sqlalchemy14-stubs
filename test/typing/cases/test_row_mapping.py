"""Row._mapping and the comparisons of a Row."""

from typing import Any
from typing import Dict
from typing import List
from typing import Optional
from typing import Tuple
from typing import TYPE_CHECKING

from sqlalchemy import create_engine
from sqlalchemy import literal
from sqlalchemy import select
from sqlalchemy.engine import LegacyRow
from sqlalchemy.engine import Row
from sqlalchemy.engine import RowMapping
from sqlalchemy.engine.result import RMKeyView
from typing_extensions import assert_type


def fetch_row(id_: int = 1) -> Row:
    stmt = select(literal(id_).label("id"), literal("a").label("name"))
    with create_engine("sqlite://").connect() as connection:
        return connection.execute(stmt).one()


def test_items_and_values() -> None:
    mapping = fetch_row()._mapping
    assert_type(mapping, RowMapping)
    for key, value in mapping.items():
        assert_type(key, str)
        assert_type(value, Any)
    for value in mapping.values():
        assert_type(value, Any)
    assert_type(list(mapping.items()), "List[Tuple[str, Any]]")
    assert_type(list(mapping.values()), "List[Any]")
    copy: Dict[str, Any] = dict(mapping.items())
    assert copy == {"id": 1, "name": "a"}
    assert {key: value for key, value in mapping.items()} == copy
    # a method of the value, so it must not be the type of the key
    number = [value for value in mapping.values()][0]
    assert number.bit_length() == 1
    assert len(mapping.items()) == len(mapping.values()) == 2
    assert ("id", 1) in mapping.items()
    assert "a" in mapping.values()


def test_mapping() -> None:
    mapping = fetch_row()._mapping
    assert_type(mapping.keys(), RMKeyView)
    assert_type(list(mapping.keys()), "List[str]")
    assert_type(mapping["id"], Any)
    assert_type(mapping.get("id"), "Optional[Any]")
    assert_type("id" in mapping, bool)
    assert_type(len(mapping), int)
    assert list(mapping) == ["id", "name"]
    assert dict(mapping) == {"id": 1, "name": "a"}
    assert dict(**mapping) == {"id": 1, "name": "a"}


def test_keys() -> None:
    keys = fetch_row().keys()
    assert_type(list(keys), "List[str]")
    assert_type("id" in keys, bool)
    assert_type(len(keys), int)
    assert keys == ["id", "name"]
    assert keys != ["id"]


def test_comparisons() -> None:
    first, second = fetch_row(1), fetch_row(2)
    assert_type(first == second, bool)
    assert_type(first != second, bool)
    assert_type(first < second, bool)
    assert_type(first <= second, bool)
    assert_type(first > second, bool)
    assert_type(first >= second, bool)
    assert first < second
    assert first == (1, "a")
    assert len({first, second, fetch_row(1)}) == 2
    assert_type(first._asdict(), "Dict[str, Any]")
    assert_type(first._fields, "Tuple[str, ...]")
    assert first._asdict() == {"id": 1, "name": "a"}


def test_row_of_an_engine_without_future() -> None:
    row = (
        create_engine("sqlite://").connect().execute(select(literal(1))).one()
    )
    assert isinstance(row, LegacyRow)
    assert_type(row.items(), "List[Tuple[str, Any]]")
    assert_type(row.values(), "List[Any]")
    assert_type(row.has_key("a"), bool)
    assert_type(list(row.iterkeys()), "List[str]")
    assert_type(list(row.itervalues()), "List[Any]")
    assert row.values() == [1]


if TYPE_CHECKING:
    for key, value in fetch_row()._mapping.items():
        key + 1  # E
    fetch_row()._asdict().id  # E
