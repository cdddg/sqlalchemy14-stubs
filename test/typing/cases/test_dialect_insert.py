"""insert() of the dialects, which has ON CONFLICT or ON DUPLICATE KEY."""

from typing import Any
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import Table
from sqlalchemy import text
from sqlalchemy import UniqueConstraint
from sqlalchemy.dialects import mysql
from sqlalchemy.dialects import postgresql
from sqlalchemy.dialects import sqlite
from sqlalchemy.orm import registry
from sqlalchemy.orm import Session
from typing_extensions import assert_type

reg: registry = registry()


@reg.mapped
class User:
    __tablename__ = "user"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)


unique = UniqueConstraint("name", name="uq_name")
table = Table(
    "account", reg.metadata, Column("name", String, primary_key=True), unique
)


def compiled(statement: Any, dialect: Any) -> str:
    return " ".join(str(statement.compile(dialect=dialect.dialect())).split())


def test_postgresql() -> None:
    stmt = postgresql.insert(User).values(id=1, name="a")
    assert_type(stmt, postgresql.Insert)
    assert isinstance(stmt, postgresql.Insert)
    update = stmt.on_conflict_do_update(
        index_elements=[User.id],
        set_={"name": stmt.excluded.name},
        where=User.name != "b",
    )
    assert_type(update, postgresql.Insert)
    expected = "ON CONFLICT (id) DO UPDATE SET name = excluded.name WHERE"
    assert expected in compiled(update, postgresql)
    nothing = stmt.on_conflict_do_nothing().returning(User.id)
    assert_type(nothing, postgresql.Insert)
    assert "ON CONFLICT DO NOTHING RETURNING" in compiled(nothing, postgresql)


def test_arguments() -> None:
    stmt = postgresql.insert(table).values(name="a")
    stmt.on_conflict_do_update(constraint=unique, set_=dict(name="b"))
    stmt.on_conflict_do_update(constraint="uq_name", set_={table.c.name: "b"})
    stmt.on_conflict_do_update("uq_name", set_=stmt.excluded)
    stmt.on_conflict_do_update(
        index_elements=("name",), index_where=text("name > 'a'"), set_={"a": 1}
    )
    stmt.on_conflict_do_nothing(index_elements=[table.c.name, "name"])


def test_sqlite() -> None:
    engine = create_engine("sqlite://")
    reg.metadata.create_all(engine)
    stmt = sqlite.insert(User).values(id=1, name="a")
    assert_type(stmt, sqlite.Insert)
    update = stmt.on_conflict_do_update(
        index_elements=["id"], set_={"name": stmt.excluded.name + "b"}
    )
    assert_type(update, sqlite.Insert)
    assert_type(stmt.on_conflict_do_nothing(), sqlite.Insert)
    with Session(engine) as session:
        session.execute(update)
        session.execute(update)
        session.execute(stmt.on_conflict_do_nothing())
        user = session.get(User, 1)
        assert user is not None
        assert user.name == "ab"


def test_mysql() -> None:
    stmt = mysql.insert(User).values(id=1, name="a")
    assert_type(stmt, mysql.Insert)
    update = stmt.on_duplicate_key_update(name=stmt.inserted.name)
    assert_type(update, mysql.Insert)
    expected = "ON DUPLICATE KEY UPDATE name = VALUES(name)"
    assert expected in compiled(update, mysql)
    assert_type(stmt.on_duplicate_key_update({"name": "b"}), mysql.Insert)


if TYPE_CHECKING:
    pg = postgresql.insert(User)
    pg.no_such_method()  # E
    pg.on_conflict_do_update(set_=[("name", "a")])  # E
    pg.on_conflict_do_update(set_="name")  # E
    pg.on_conflict_do_update(index_elements=5, set_={})  # E
    pg.on_conflict_do_nothing(no_such_argument=1)  # E
    pg.on_duplicate_key_update(name="a")  # E
    sqlite.insert(User).on_conflict_do_nothing(constraint="a")  # E
    mysql.insert(User).on_conflict_do_nothing()  # E
