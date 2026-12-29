"""The names of the operators before 1.4, like notin_(), are still there."""

import pytest
from sqlalchemy import Column
from sqlalchemy import column
from sqlalchemy import create_engine
from sqlalchemy import func
from sqlalchemy import Integer
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy import Table
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import registry
from sqlalchemy.orm import Session
from sqlalchemy.sql.elements import ColumnElement
from sqlalchemy.types import Boolean
from sqlalchemy.types import NullType
from typing_extensions import assert_type

reg: registry = registry()


@reg.mapped
class User:
    __table__ = Table(
        "user",
        reg.metadata,
        Column("id", Integer, primary_key=True),
        Column("name", String),
    )
    id: Mapped[int]
    name: Mapped[str]

    def __repr__(self) -> str:
        return str(self.name)


def test_mapped() -> None:
    def check(id_: "Mapped[int]", name: "Mapped[str]") -> None:
        assert_type(id_.notin_([1]), ColumnElement[Boolean])
        assert_type(id_.isnot(None), ColumnElement[Boolean])
        assert_type(id_.isnot_distinct_from(1), ColumnElement[Boolean])
        assert_type(name.notlike("a%"), ColumnElement[Boolean])
        assert_type(name.notilike("a%", escape="/"), ColumnElement[Boolean])
        assert_type(name.nullsfirst(), ColumnElement[NullType])
        assert_type(name.nullslast(), ColumnElement[NullType])

    check(User.id, User.name)


def test_expressions() -> None:
    plain = Column("plain", Integer)
    assert_type(plain.notin_([1]), ColumnElement[Boolean])
    assert_type(plain.desc().nullslast(), ColumnElement[NullType])
    assert_type(column("a").isnot(None), ColumnElement[Boolean])
    assert_type(func.lower("a").notlike("a%"), ColumnElement[Boolean])
    assert_type((plain + 1).notin_([1]), ColumnElement[Boolean])


def test_same_as_new_names() -> None:
    assert str(User.id.notin_([1])) == str(User.id.not_in([1]))
    assert str(User.id.isnot(None)) == str(User.id.is_not(None))
    assert str(User.id.nullslast()) == str(User.id.nulls_last())


def test_query() -> None:
    engine = create_engine("sqlite://")
    reg.metadata.create_all(engine)
    with Session(engine) as session:
        for name in ("a", "b", None):
            user = User()
            if name is not None:
                user.name = name
            session.add(user)
            session.flush()
        statement = (
            select(User)
            .where(User.name.isnot(None), User.name.notin_(["a"]))
            .where(~User.id.notin_([1, 2, 3]) & User.name.notlike("c%"))
            .order_by(User.name.desc().nullslast())
        )
        found = session.execute(statement).scalars().all()
        assert [user.name for user in found] == ["b"]


def test_wrong() -> None:
    plain = Column("plain", Integer)
    with pytest.raises(TypeError):
        plain.notin_()  # E
    with pytest.raises(TypeError):
        plain.isnot()  # E
    with pytest.raises(TypeError):
        plain.nullslast(1)  # E
