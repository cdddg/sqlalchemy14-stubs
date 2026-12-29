"""`sqlalchemy/sqlalchemy2-stubs#184`: server_default together with default."""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import DateTime
from sqlalchemy import func
from sqlalchemy import Integer
from sqlalchemy import text
from typing_extensions import assert_type
from typing_extensions import Never


def now() -> datetime:
    return datetime(2000, 1, 1)


def test_type_only() -> None:
    column = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=now,
        nullable=False,
    )
    assert_type(column, "Column[DateTime, Never]")
    assert isinstance(column.type, DateTime)
    assert column.default is not None
    assert column.server_default is not None


def test_with_name() -> None:
    column = Column("a", DateTime, server_default=func.now(), default=now)
    assert_type(column, "Column[DateTime, None]")
    assert isinstance(column.type, DateTime)


def test_onupdate() -> None:
    column = Column(
        Integer, server_default=text("1"), default=1, onupdate=lambda: 2
    )
    assert_type(column, "Column[Integer, None]")
    assert isinstance(column.type, Integer)


if TYPE_CHECKING:
    Column(Integer, server_default=1)  # E
    Column(Integer, server_default=now)  # E
    Column(Integer, nullable="no")  # E
