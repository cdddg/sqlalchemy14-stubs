"""Every method of the results of a connection and a session."""

from typing import Any
from typing import List
from typing import Mapping
from typing import Optional
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import Integer
from sqlalchemy import MetaData
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy import Table
from sqlalchemy.engine import Connection
from sqlalchemy.engine import CursorResult
from sqlalchemy.engine import FrozenResult
from sqlalchemy.engine import IteratorResult
from sqlalchemy.engine import MappingResult
from sqlalchemy.engine import MergedResult
from sqlalchemy.engine import Result
from sqlalchemy.engine import Row
from sqlalchemy.engine import ScalarResult
from sqlalchemy.engine.result import RMKeyView
from sqlalchemy.sql import Select
from typing_extensions import assert_type

metadata = MetaData()
user = Table(
    "user",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("name", String(10)),
)
ALL = select(user).order_by(user.c.id)
ONE = select(user).where(user.c.id == 1)


def new_connection() -> Connection:
    connection = create_engine("sqlite://").connect()
    metadata.create_all(connection)
    connection.execute(user.insert(), [{"name": "a"}, {"name": "b"}])
    return connection


def test_result() -> None:
    connection = new_connection()

    def result() -> Result:
        return connection.execute(ALL)

    assert_type(result().keys(), RMKeyView)
    assert_type(result().all(), "List[Row]")
    assert_type(result().fetchall(), "List[Row]")
    assert_type(result().fetchmany(1), "List[Row]")
    assert_type(result().fetchone(), "Optional[Row]")
    assert_type(result().first(), "Optional[Row]")
    assert_type(next(result()), Row)
    assert_type(list(result()), "List[Row]")
    assert_type(list(result().partitions(1)), "List[List[Row]]")
    assert_type(result().unique(), "Result[Any]")
    assert_type(result().yield_per(1), "Result[Any]")
    assert_type(result().columns("name"), "Result[Any]")
    assert_type(result().scalars(), "ScalarResult[Any]")
    assert_type(result().mappings(), MappingResult)
    for row in result():
        assert_type(row, Row)
    assert len(result().all()) == len(result().fetchall()) == 2
    assert len(result().fetchmany(1)) == 1
    assert [len(rows) for rows in result().partitions(1)] == [1, 1]
    assert result().columns("name", "id").first() == ("a", 1)
    first = result().fetchone()
    assert first is not None and first.name == "a"


def test_one() -> None:
    connection = new_connection()
    assert_type(connection.execute(ONE).one(), Row)
    assert_type(connection.execute(ONE).one_or_none(), "Optional[Row]")
    assert_type(connection.execute(ONE).scalar(), "Optional[Any]")
    assert_type(connection.execute(ONE).scalar_one(), Any)
    assert_type(connection.execute(ONE).scalar_one_or_none(), "Optional[Any]")
    assert connection.execute(ONE).one() == (1, "a")


def test_freeze_and_merge() -> None:
    connection = new_connection()
    frozen = connection.execute(ALL).freeze()
    assert_type(frozen, FrozenResult)
    assert_type(frozen(), IteratorResult)
    assert_type(frozen.with_new_rows([(3, "c")]), FrozenResult)
    assert frozen().all() == frozen().all()
    assert frozen.with_new_rows([(3, "c")])().all() == [(3, "c")]
    merged = connection.execute(ALL).merge(connection.execute(ONE))
    assert_type(merged, MergedResult)
    assert len(merged.all()) == 3


def test_scalars() -> None:
    connection = new_connection()

    def names(stmt: Select = ALL) -> "ScalarResult[str]":
        return connection.execute(stmt).scalars("name")

    assert_type(names().all(), "List[str]")
    assert_type(names().fetchall(), "List[str]")
    assert_type(names().fetchmany(1), "List[str]")
    assert_type(names().first(), "Optional[str]")
    assert_type(names().unique(), "ScalarResult[str]")
    assert_type(next(names()), str)
    assert_type(list(names()), "List[str]")
    assert_type(list(names().partitions(1)), "List[List[str]]")
    for name in names():
        assert_type(name, str)
    assert names().all() == names().fetchall() == ["a", "b"]
    assert list(names().partitions(1)) == [["a"], ["b"]]
    assert_type(names(ONE).one_or_none(), "Optional[str]")
    assert_type(names(ONE).one(), str)


def test_mappings() -> None:
    connection = new_connection()

    def mappings(stmt: Select = ALL) -> MappingResult:
        return connection.execute(stmt).mappings()

    assert_type(mappings().keys(), RMKeyView)
    assert_type(mappings().all(), "List[Mapping[Any, Any]]")
    assert_type(mappings().fetchall(), "List[Mapping[Any, Any]]")
    assert_type(mappings().fetchmany(1), "List[Mapping[Any, Any]]")
    assert_type(mappings().fetchone(), "Optional[Mapping[Any, Any]]")
    assert_type(mappings().first(), "Optional[Mapping[Any, Any]]")
    assert_type(mappings(ONE).one(), "Mapping[Any, Any]")
    assert_type(mappings(ONE).one_or_none(), "Optional[Mapping[Any, Any]]")
    assert_type(mappings().unique(), MappingResult)
    assert_type(mappings().columns("name"), MappingResult)
    assert_type(next(mappings()), "Mapping[Any, Any]")
    assert_type(list(mappings()), "List[Mapping[Any, Any]]")
    assert_type(
        list(mappings().partitions(1)), "List[List[Mapping[Any, Any]]]"
    )
    for mapping in mappings():
        assert_type(mapping, "Mapping[Any, Any]")
    assert mappings().columns("name").all() == [{"name": "a"}, {"name": "b"}]


def test_cursor_result() -> None:
    connection = new_connection()
    result = connection.execute(user.insert(), {"id": 7})
    assert_type(result, CursorResult)
    assert_type(result.rowcount, int)
    assert_type(result.returns_rows, bool)
    assert_type(result.is_insert, bool)
    assert_type(result.inserted_primary_key, Row)
    assert_type(result.lastrowid, Any)
    assert result.inserted_primary_key == (7,)
    assert result.lastrowid == 7
    assert result.is_insert
    returns_rows = result.returns_rows
    assert not returns_rows
    assert connection.execute(user.delete()).rowcount == 3


if TYPE_CHECKING:
    result: Result = new_connection().execute(ALL)
    result.first().id  # E
    result.fetchmany("1")  # E
    result.one_or_none().id  # E
    result.mappings().first()["id"]  # E
    result.partitions(1).all()  # E
