"""`sqlalchemy/sqlalchemy2-stubs#181`: asc() with a mapped attribute."""

from typing import Any
from typing import TYPE_CHECKING

from sqlalchemy import asc
from sqlalchemy import Column
from sqlalchemy import desc
from sqlalchemy import Integer
from sqlalchemy import nulls_first
from sqlalchemy import nulls_last
from sqlalchemy import select
from sqlalchemy import Table
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import registry
from sqlalchemy.sql.elements import UnaryExpression
from sqlalchemy.sql.sqltypes import NullType
from typing_extensions import assert_type

reg: registry = registry()


@reg.mapped
class User:
    __table__ = Table(
        "user", reg.metadata, Column("id", Integer, primary_key=True)
    )
    id: Mapped[int]


def test_mapped_attribute() -> None:
    assert_type(asc(User.id), UnaryExpression[NullType])
    assert_type(desc(User.id), UnaryExpression[NullType])
    stmt = select(User.id).order_by(
        asc(User.id),
        desc(User.id),
        nulls_first(User.id),
        nulls_last(User.id),
        nulls_first(desc(User.id)),
        User.id.desc(),
    )
    assert """"user".id ASC, "user".id DESC""" in str(stmt)


def test_other_arguments() -> None:
    column: "Column[Any]" = User.__table__.c.id
    assert str(asc(column)) == '"user".id ASC'
    assert str(desc("id")) == "id DESC"


if TYPE_CHECKING:
    asc()  # E
    desc(User.id, User.id)  # E
