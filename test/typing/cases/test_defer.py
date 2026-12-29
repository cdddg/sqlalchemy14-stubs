"""defer() and undefer() accept the attribute of a class."""

from typing import Any
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import insert
from sqlalchemy import inspect
from sqlalchemy import Integer
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy.orm import aliased
from sqlalchemy.orm import column_property
from sqlalchemy.orm import defer
from sqlalchemy.orm import deferred
from sqlalchemy.orm import Load
from sqlalchemy.orm import registry
from sqlalchemy.orm import Session
from sqlalchemy.orm import undefer

reg: registry = registry()


@reg.mapped
class User:
    __tablename__ = "user"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    note = deferred(Column(String))
    # the plugin needs an annotation to know the class
    next_id = column_property(id + 1)  # E[mypy-plugin]


def unloaded(*options: Any) -> Any:
    engine = create_engine("sqlite://")
    reg.metadata.create_all(engine)
    with engine.begin() as connection:
        connection.execute(insert(User), {"id": 1})
    with Session(engine) as session:
        stmt = select(User).options(*options)
        user = session.execute(stmt).scalar_one()
        return inspect(user).unloaded


def test_defer() -> None:
    assert unloaded() == {"note"}
    assert unloaded(defer(User.name)) == {"note", "name"}
    assert unloaded(defer("name")) == {"note", "name"}
    assert unloaded(defer(User.name, raiseload=True)) == {"note", "name"}
    assert unloaded(defer(User.next_id)) == {"note", "next_id"}


def test_undefer() -> None:
    assert unloaded(undefer(User.note)) == set()
    assert unloaded(undefer("note")) == set()


def test_load() -> None:
    load = Load(User).undefer(User.note).defer(User.name)
    assert unloaded(load) == {"name"}
    assert unloaded(Load(User).undefer("note").defer("name")) == {"name"}


def test_alias() -> None:
    alias = aliased(User)
    stmt = select(alias).options(defer(alias.name))
    assert "name" not in str(stmt)


if TYPE_CHECKING:
    defer(1)  # E
    undefer(1)  # E
    defer(User)  # E
    # deprecated since SQLAlchemy 0.9
    defer("name", "note")  # E
    defer(User.name, raiseload="yes")  # E
    Load(User).defer(1)  # E
    Load(User).undefer(1)  # E
