"""`sqlalchemy/sqlalchemy2-stubs#153`: Column with an instance of a type that
is also a schema item, such as Enum and Boolean."""

import enum
from typing import TYPE_CHECKING

from sqlalchemy import Boolean
from sqlalchemy import CheckConstraint
from sqlalchemy import Column
from sqlalchemy import Enum
from sqlalchemy import ForeignKey
from sqlalchemy import Integer
from sqlalchemy.dialects import mysql
from sqlalchemy.dialects import postgresql
from sqlalchemy.sql.sqltypes import NullType
from typing_extensions import assert_type
from typing_extensions import Never


class FileType(str, enum.Enum):
    CSV = "CSV"
    XLSX = "XLSX"


file_type = postgresql.ENUM(FileType, name="file_type")


def test_enum() -> None:
    column = Column(Enum(FileType))
    assert_type(column, "Column[Enum[FileType], None]")
    assert isinstance(column.type, Enum)
    named = Column("a", Enum(FileType))
    assert_type(named, "Column[Enum[FileType], None]")
    by_class: "Column[Enum]" = Column(Enum)
    assert isinstance(by_class.type, Enum)
    words = Column(Enum("a", "b"), nullable=False)
    assert_type(words, "Column[Enum[str], Never]")


def test_dialect_enum() -> None:
    column = Column(file_type)
    assert_type(column, "Column[postgresql.ENUM[FileType], None]")
    assert isinstance(column.type, postgresql.ENUM)
    named = Column("a", file_type)
    assert_type(named, "Column[postgresql.ENUM[FileType], None]")
    assert_type(Column(mysql.ENUM("a")), "Column[mysql.ENUM[str], None]")


def test_boolean() -> None:
    column = Column(Boolean())
    assert_type(column, "Column[Boolean, None]")
    assert isinstance(column.type, Boolean)
    assert_type(Column("a", Boolean(), default=True), "Column[Boolean, None]")
    assert_type(Column(Boolean), "Column[Boolean, None]")


def test_type_and_schema_items() -> None:
    column = Column(Integer(), ForeignKey("a.id"), index=True)
    assert_type(column, "Column[Integer, None]")
    assert isinstance(column.type, Integer)
    column = Column("a", Integer, ForeignKey("a.id"))
    assert_type(column, "Column[Integer, None]")
    assert_type(
        Column(Boolean(), CheckConstraint("a")), "Column[Boolean, None]"
    )


def test_no_type() -> None:
    column = Column(ForeignKey("a.id"))
    assert_type(column, "Column[NullType, None]")
    assert isinstance(column.type, NullType)
    assert_type(Column("a", ForeignKey("a.id")), "Column[NullType, None]")
    assert_type(Column("a"), "Column[NullType, None]")
    assert_type(Column(), "Column[NullType, None]")
    assert_type(
        Column(ForeignKey("a.id"), index=True), "Column[NullType, None]"
    )


if TYPE_CHECKING:
    Column(1)  # E
    Column(FileType)  # E
    Column("a", "b")  # E
    Column("a", int)  # E
