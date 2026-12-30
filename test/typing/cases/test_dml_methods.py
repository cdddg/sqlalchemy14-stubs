"""Every method of insert(), update() and delete()."""

from typing import Any
from typing import Optional
from typing import TYPE_CHECKING
from typing import Union

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import delete
from sqlalchemy import insert
from sqlalchemy import Integer
from sqlalchemy import MetaData
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy import Table
from sqlalchemy import update
from sqlalchemy.engine import Connection
from sqlalchemy.engine import CursorResult
from sqlalchemy.sql import ClauseElement
from sqlalchemy.sql import Delete
from sqlalchemy.sql import Insert
from sqlalchemy.sql import Update
from sqlalchemy.sql.base import ImmutableColumnCollection
from sqlalchemy.sql.compiler import SQLCompiler
from sqlalchemy.sql.elements import BooleanClauseList
from typing_extensions import assert_type

metadata = MetaData()
user = Table(
    "user",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("name", String(10)),
)


def new_connection() -> Connection:
    connection = create_engine("sqlite://").connect()
    metadata.create_all(connection)
    connection.execute(insert(user), [{"name": "a"}, {"name": "b"}])
    return connection


def test_insert() -> None:
    connection = new_connection()
    stmt = insert(user)
    assert_type(stmt, Insert)
    assert_type(stmt.values(name="c"), Insert)
    assert_type(stmt.values([{"name": "c"}, {"name": "d"}]), Insert)
    assert_type(stmt.returning(user.c.id), Insert)
    assert_type(
        stmt.returning(user.c.id).exported_columns,
        "ImmutableColumnCollection[Any]",
    )
    assert_type(stmt.return_defaults(), Insert)
    assert_type(stmt.inline(), Insert)
    assert_type(stmt.from_select(["name"], select(user.c.name)), Insert)
    assert_type(stmt.prefix_with("OR REPLACE"), Insert)
    assert_type(stmt.with_hint("a"), Insert)
    assert_type(stmt.execution_options(a=1), Insert)
    assert_type(stmt.compile(), SQLCompiler)
    assert_type(connection.execute(stmt.values(name="c")), CursorResult)
    connection.execute(stmt.from_select(["name"], select(user.c.name)))
    assert len(connection.execute(select(user)).all()) == 6


def test_update() -> None:
    connection = new_connection()
    stmt = update(user)
    assert_type(stmt, Update)
    assert_type(stmt.where(user.c.id == 1, user.c.name == "a"), Update)
    assert_type(stmt.filter(user.c.id == 1), Update)
    assert_type(stmt.filter_by(id=1), Update)
    assert_type(stmt.values(name="c"), Update)
    assert_type(stmt.values({user.c.name: "c"}), Update)
    assert_type(stmt.ordered_values((user.c.name, "c")), Update)
    assert_type(stmt.with_dialect_options(mysql_limit=1), Update)
    assert_type(stmt.returning(user.c.id), Update)
    assert_type(stmt.return_defaults(), Update)
    assert_type(stmt.inline(), Update)
    assert_type(stmt.prefix_with("a"), Update)
    assert_type(stmt.execution_options(synchronize_session="fetch"), Update)
    result = connection.execute(stmt.filter_by(id=1).values(name="c"))
    assert result.rowcount == 1
    result = connection.execute(stmt.ordered_values((user.c.name, "d")))
    assert result.rowcount == 2


def test_delete() -> None:
    connection = new_connection()
    stmt = delete(user)
    assert_type(stmt, Delete)
    assert_type(stmt.where(user.c.id == 1, user.c.name == "a"), Delete)
    assert_type(stmt.filter(user.c.id == 1), Delete)
    assert_type(stmt.filter_by(id=1), Delete)
    assert_type(stmt.returning(user.c.id), Delete)
    assert_type(stmt.prefix_with("a"), Delete)
    assert_type(stmt.execution_options(synchronize_session=False), Delete)
    assert connection.execute(stmt.where(user.c.id == 1)).rowcount == 1
    assert connection.execute(stmt).rowcount == 1


def test_whereclause() -> None:
    assert_type(
        update(user).whereclause,
        "Optional[Union[BooleanClauseList[Any], ClauseElement]]",
    )
    assert_type(
        delete(user).whereclause,
        "Optional[Union[BooleanClauseList[Any], ClauseElement]]",
    )
    assert update(user).whereclause is None
    where = delete(user).where(user.c.id == 1).whereclause
    assert where is not None
    assert str(where.compile()) == '"user".id = :id_1'


if TYPE_CHECKING:
    insert(user).where(user.c.id == 1)  # E
    delete(user).values(name="a")  # E
    delete(user).whereclause.compile()  # E
