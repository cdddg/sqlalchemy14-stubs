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


class FileType(str, enum.Enum):
    CSV = "CSV"
    XLSX = "XLSX"


file_type = postgresql.ENUM(FileType, name="file_type")


def test_enum() -> None:
    column = Column(Enum(FileType))
    assert_type(column, "Column[Enum]")
    assert isinstance(column.type, Enum)
    assert_type(Column("a", Enum(FileType)), "Column[Enum]")
    assert_type(Column(Enum), "Column[Enum]")
    assert_type(Column(Enum("a", "b"), nullable=False), "Column[Enum]")


def test_dialect_enum() -> None:
    column = Column(file_type)
    assert_type(column, "Column[postgresql.ENUM]")
    assert isinstance(column.type, postgresql.ENUM)
    assert_type(Column("a", file_type), "Column[postgresql.ENUM]")
    assert_type(Column(mysql.ENUM("a")), "Column[mysql.ENUM]")


def test_boolean() -> None:
    column = Column(Boolean())
    assert_type(column, "Column[Boolean]")
    assert isinstance(column.type, Boolean)
    assert_type(Column("a", Boolean(), default=True), "Column[Boolean]")
    assert_type(Column(Boolean), "Column[Boolean]")


def test_type_and_schema_items() -> None:
    column = Column(Integer(), ForeignKey("a.id"), index=True)
    assert_type(column, "Column[Integer]")
    assert isinstance(column.type, Integer)
    column = Column("a", Integer, ForeignKey("a.id"))
    assert_type(column, "Column[Integer]")
    assert_type(Column(Boolean(), CheckConstraint("a")), "Column[Boolean]")


def test_no_type() -> None:
    column = Column(ForeignKey("a.id"))
    assert_type(column, "Column[NullType]")
    assert isinstance(column.type, NullType)
    assert_type(Column("a", ForeignKey("a.id")), "Column[NullType]")
    assert_type(Column("a"), "Column[NullType]")
    assert_type(Column(), "Column[NullType]")
    assert_type(Column(ForeignKey("a.id"), index=True), "Column[NullType]")


if TYPE_CHECKING:
    Column(1)  # E
    Column(FileType)  # E
    Column("a", "b")  # E
    Column("a", int)  # E
