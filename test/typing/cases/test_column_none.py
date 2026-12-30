"""None as an argument of Column is skipped, the SQL type is then the one of the
column of the ForeignKey."""

from typing import Any
from typing import Optional
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import ForeignKey
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy.orm import registry
from sqlalchemy.sql.sqltypes import NullType
from typing_extensions import assert_type
from typing_extensions import Never

reg: registry = registry()


@reg.mapped
class Parent:
    __tablename__ = "parent"
    id = Column(Integer, primary_key=True)


def optional_key(name: str, target: Optional[str]) -> Any:
    column = Column(name, Integer, ForeignKey(target) if target else None)
    assert_type(column, "Column[Integer, None]")
    return column


def test_foreign_key_type() -> None:
    nullable = Column("a", None, ForeignKey("parent.id"))
    assert_type(nullable, "Column[NullType, None]")
    required = Column("b", None, ForeignKey("parent.id"), nullable=False)
    assert_type(required, "Column[NullType, Never]")
    no_name = Column(None, ForeignKey("parent.id"), primary_key=True)
    assert_type(no_name, "Column[NullType, Never]")
    assert no_name.name is None
    assert len(required.foreign_keys) == 1


def test_optional_argument() -> None:
    assert optional_key("a", None).foreign_keys == set()
    assert len(optional_key("a", "parent.id").foreign_keys) == 1


def test_every_overload() -> None:
    none = None
    assert_type(Column("a", Integer, none), "Column[Integer, None]")
    assert_type(
        Column("a", Integer, none, nullable=False), "Column[Integer, Never]"
    )
    assert_type(
        Column("a", Integer, none, primary_key=True), "Column[Integer, Never]"
    )
    assert_type(Column(Integer, none), "Column[Integer, None]")
    assert_type(
        Column(Integer, none, nullable=False), "Column[Integer, Never]"
    )
    assert_type(
        Column(Integer, none, primary_key=True), "Column[Integer, Never]"
    )
    assert_type(Column("a", none), "Column[NullType, None]")
    assert_type(Column("a", none, nullable=False), "Column[NullType, Never]")
    assert_type(Column("a", none, primary_key=True), "Column[NullType, Never]")
    assert_type(Column(none), "Column[NullType, None]")
    assert_type(Column(none, nullable=False), "Column[NullType, Never]")
    assert_type(Column(none, primary_key=True), "Column[NullType, Never]")


if TYPE_CHECKING:
    Column("a", None, "parent.id")  # E
    Column("a", 5)  # E
    Column("a", String, 5)  # E
