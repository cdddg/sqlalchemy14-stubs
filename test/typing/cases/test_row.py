"""A column of a Row which has the name of a method of Sequence."""

from typing import Any
from typing import List
from typing import TYPE_CHECKING

from sqlalchemy import create_engine
from sqlalchemy import func
from sqlalchemy import literal
from sqlalchemy import select
from sqlalchemy.engine import Row
from sqlalchemy.orm import Session
from typing_extensions import assert_type


def fetch_row() -> Row:
    count = func.count().label("count")
    stmt = select(count, literal(7).label("index"), literal("a").label("name"))
    with Session(create_engine("sqlite://")) as session:
        return session.execute(stmt).one()


def test_columns() -> None:
    row = fetch_row()
    assert row.count + 1 == 2
    assert row.index + 1 == 8
    number: int = row.count
    assert number == 1
    assert_type(row.count, Any)
    assert_type(row.index, Any)
    assert row.name == "a"


def test_method_of_sequence() -> None:
    # without a column of this name it is the method
    with Session(create_engine("sqlite://")) as session:
        row = session.execute(select(literal(7).label("a"))).one()
    assert row.count(7) == 1
    assert row.index(7) == 0


def test_sequence() -> None:
    row = fetch_row()
    assert len(row) == 3
    assert row[0] == 1
    assert list(row) == [1, 7, "a"]
    values: List[Any] = [value for value in row]
    assert 7 in values
    _, _, name = row
    assert name == "a"
    keys = row.keys()
    assert_type(keys, List[str])
    assert list(keys) == ["count", "index", "name"]


if TYPE_CHECKING:
    row: Row = fetch_row()
    len(row) + "a"  # E
    row.keys().no_such_method  # E
