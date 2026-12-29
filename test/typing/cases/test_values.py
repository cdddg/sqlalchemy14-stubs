"""`sqlalchemy/sqlalchemy2-stubs#228`: values() with column()."""

from typing import Any
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import column
from sqlalchemy import Integer
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy import values
from sqlalchemy.sql.base import ImmutableColumnCollection
from sqlalchemy.sql.elements import ColumnElement
from sqlalchemy.sql.selectable import Values
from typing_extensions import assert_type


def test_lowercase_column() -> None:
    construct = values(
        column("x", Integer), column("y", String), name="my_values"
    ).data([(1, "a"), (2, "b")])
    assert_type(construct, Values)
    assert isinstance(construct, Values)
    assert_type(construct.c, "ImmutableColumnCollection[ColumnElement[Any]]")
    assert "VALUES" in str(select(construct.c.x, construct.c.y))


def test_schema_column() -> None:
    construct = values(Column("x", Integer), name="my_values").data([(1,)])
    assert_type(construct, Values)
    assert "VALUES" in str(select(construct.c.x))


if TYPE_CHECKING:
    values("x", name="my_values")  # E
    values(Integer, name="my_values")  # E
    unused: "ColumnElement[Any]" = values(column("x"))  # E
    unused_collection: "ImmutableColumnCollection[Any]" = values().c
