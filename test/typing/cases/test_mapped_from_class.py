"""An attribute with the annotation Mapped, when it is read from the class.

New versions of mypy used Any for it.
"""

from typing import List

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import insert
from sqlalchemy import Integer
from sqlalchemy import select
from sqlalchemy import Table
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import registry
from sqlalchemy.orm import Session
from sqlalchemy.sql.elements import ColumnElement
from sqlalchemy.types import Boolean
from typing_extensions import assert_type

reg: registry = registry()


@reg.mapped
class User:
    __table__ = Table(
        "user", reg.metadata, Column("id", Integer, primary_key=True)
    )
    id: Mapped[int]


def test_class() -> None:
    assert_type(User.id, Mapped[int])
    assert_type(User.id == 1, ColumnElement[Boolean])
    assert_type(User.id.not_in([1]), ColumnElement[Boolean])
    assert str(User.id == 1) == '"user".id = :id_1'


def test_select() -> None:
    engine = create_engine("sqlite://")
    reg.metadata.create_all(engine)
    with Session(engine) as session:
        session.execute(insert(User).values(id=3))
        found = session.execute(select(User.id)).scalars().all()
        assert_type(found, List[int])  # E[pyrefly]
        assert found == [3]


def test_wrong() -> None:
    try:
        User.id.not_in()  # E
    except TypeError:
        pass
    else:
        raise AssertionError("no TypeError")
