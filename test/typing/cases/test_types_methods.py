"""Attributes and methods of the type of a column."""

from datetime import date
from datetime import datetime
from datetime import time
from datetime import timedelta
from typing import Any
from typing import List
from typing import Optional
from typing import Type
from typing import TYPE_CHECKING

from sqlalchemy import ARRAY
from sqlalchemy import BigInteger
from sqlalchemy import Boolean
from sqlalchemy import cast
from sqlalchemy import create_engine
from sqlalchemy import Date
from sqlalchemy import DateTime
from sqlalchemy import Enum
from sqlalchemy import Float
from sqlalchemy import Integer
from sqlalchemy import Interval
from sqlalchemy import JSON
from sqlalchemy import LargeBinary
from sqlalchemy import literal
from sqlalchemy import Numeric
from sqlalchemy import select
from sqlalchemy import SMALLINT
from sqlalchemy import SmallInteger
from sqlalchemy import String
from sqlalchemy import Time
from sqlalchemy import TypeDecorator
from sqlalchemy.dialects.sqlite.base import SQLiteDialect
from sqlalchemy.engine import Dialect
from sqlalchemy.sql.type_api import TypeEngine
from sqlalchemy.sql.type_api import Variant
from sqlalchemy.types import to_instance
from typing_extensions import assert_type


class Upper(TypeDecorator[str]):
    impl = String
    cache_ok = True

    def process_bind_param(
        self, value: Optional[str], dialect: Dialect
    ) -> Optional[str]:
        return value and value.upper()

    def process_result_value(
        self, value: Optional[Any], dialect: Dialect
    ) -> Optional[str]:
        return value and str(value).lower()


def test_attributes() -> None:
    assert_type(String(5).length, "Optional[int]")
    assert_type(String(5, collation="NOCASE").collation, "Optional[str]")
    assert_type(Numeric(10, 2).precision, "Optional[int]")
    assert_type(Numeric(10, 2).scale, "Optional[int]")
    assert_type(Numeric(asdecimal=False).asdecimal, bool)
    assert_type(Float(5).precision, "Optional[int]")
    assert_type(DateTime(timezone=True).timezone, bool)
    assert_type(Enum("a", "b").enums, "List[str]")
    assert_type(Enum("a", "b", name="c").name, "Optional[str]")
    assert_type(LargeBinary(5).length, "Optional[int]")
    assert_type(ARRAY(Integer, dimensions=1).dimensions, "Optional[int]")
    assert_type(JSON(none_as_null=True).none_as_null, bool)
    assert Enum("a", "b").enums == ["a", "b"]
    assert Numeric(10, 2).scale == 2


def test_python_type() -> None:
    assert_type(Integer().python_type, "Type[int]")
    assert_type(BigInteger().python_type, "Type[int]")
    assert_type(String().python_type, "Type[str]")
    assert_type(Boolean().python_type, "Type[bool]")
    assert_type(Date().python_type, "Type[date]")
    assert_type(DateTime().python_type, "Type[datetime]")
    assert_type(Time().python_type, "Type[time]")
    assert_type(Interval().python_type, "Type[timedelta]")
    assert_type(ARRAY(Integer).python_type, "Type[List[Any]]")
    assert Integer().python_type is int
    assert Boolean().python_type is bool
    assert DateTime().python_type is datetime
    assert Interval().python_type is timedelta


def test_methods() -> None:
    dialect = SQLiteDialect()
    assert_type(Integer().compile(dialect=dialect), str)
    assert_type(Integer().dialect_impl(dialect), "TypeEngine[Any]")
    assert_type(Integer().as_generic(), "TypeEngine[Any]")
    assert_type(Integer().copy(), Integer)
    assert_type(Integer().compare_values(1, 1), bool)
    assert_type(Integer().evaluates_none(), Integer)
    assert_type(Integer().with_variant(BigInteger(), "mysql"), "Variant[int]")
    processor = Upper().bind_processor(dialect)
    assert processor("a") == "A"
    assert_type(Integer().coerce_compared_value(None, 1), "TypeEngine[Any]")
    assert String(5).compile(dialect=dialect) == "VARCHAR(5)"
    assert isinstance(Integer().dialect_impl(dialect), Integer)
    assert isinstance(SMALLINT().as_generic(), SmallInteger)
    assert to_instance(Integer) is not None


def test_decorator() -> None:
    type_ = Upper(10)
    assert_type(type_, Upper)
    assert_type(type_.copy(), Upper)
    assert_type(type_.load_dialect_impl(SQLiteDialect()), "TypeEngine[Any]")
    assert_type(type_.type_engine(SQLiteDialect()), "TypeEngine[Any]")
    with create_engine("sqlite://").connect() as connection:
        stmt = select(literal("a", Upper), cast(literal("b", Upper), String))
        assert connection.execute(stmt).one() == ("a", "B")


if TYPE_CHECKING:
    Integer().python_type.year  # E
    String("a")  # E
    Enum("a").enums.a  # E
    String(5).compile().id  # E
