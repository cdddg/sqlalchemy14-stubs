"""The attributes of SQL types."""

import operator
from typing import Any
from typing import Callable
from typing import Optional
from typing import Tuple
from typing import TYPE_CHECKING

from sqlalchemy import Boolean
from sqlalchemy import DateTime
from sqlalchemy import Enum
from sqlalchemy import Float
from sqlalchemy import LargeBinary
from sqlalchemy import MetaData
from sqlalchemy import Numeric
from sqlalchemy import PickleType
from sqlalchemy import Time
from sqlalchemy.dialects import mysql
from sqlalchemy.dialects import postgresql
from typing_extensions import assert_type


class Money(Numeric):
    precision = 10
    scale = 2


class Status(Enum):
    name = "status"


def test_numeric() -> None:
    type_ = Numeric(10, 2)
    assert_type(type_.precision, "Optional[int]")
    assert_type(type_.scale, "Optional[int]")
    assert_type(type_.decimal_return_scale, "Optional[int]")
    assert_type(type_.asdecimal, bool)
    assert_type(Float(5).precision, "Optional[int]")
    assert_type(Float().scale, "Optional[int]")
    assert_type(Float().decimal_return_scale, "Optional[int]")
    assert_type(Float().asdecimal, bool)
    assert type_.precision == 10 and type_.scale == 2 and type_.asdecimal
    assert Numeric().precision is None
    assert not Float().asdecimal
    copy = Numeric(type_.precision, type_.scale, asdecimal=type_.asdecimal)
    assert copy.precision == 10
    type_.precision = None


def test_date_and_time() -> None:
    assert_type(DateTime(timezone=True).timezone, bool)
    assert_type(Time().timezone, bool)
    assert DateTime(timezone=True).timezone and not Time().timezone
    assert_type(postgresql.TIMESTAMP(precision=3).precision, "Optional[int]")
    assert_type(postgresql.TIME(precision=3).precision, "Optional[int]")
    assert_type(
        postgresql.INTERVAL(fields="DAY", precision=2).precision,
        "Optional[int]",
    )
    assert_type(postgresql.INTERVAL(fields="DAY").fields, "Optional[str]")
    assert_type(mysql.DATETIME(fsp=3).fsp, "Optional[int]")
    assert_type(mysql.TIMESTAMP(fsp=3).fsp, "Optional[int]")
    assert_type(mysql.TIME(fsp=3).fsp, "Optional[int]")
    assert_type(mysql.YEAR(display_width=4).display_width, "Optional[int]")
    assert postgresql.TIMESTAMP(precision=3).precision == 3
    assert postgresql.INTERVAL(fields="DAY").fields == "DAY"
    assert mysql.DATETIME().fsp is None


def test_length() -> None:
    assert_type(LargeBinary(3).length, "Optional[int]")
    assert_type(mysql.BIT(3).length, "Optional[int]")
    assert_type(postgresql.BIT(3).length, "Optional[int]")
    assert_type(postgresql.BIT(3).varying, bool)
    assert LargeBinary().length is None and postgresql.BIT(3).length == 3


def test_enum() -> None:
    metadata = MetaData()
    type_ = Enum("a", "b", name="c", metadata=metadata, native_enum=False)
    assert_type(type_.name, "Optional[str]")
    assert_type(type_.schema, "Optional[str]")
    assert_type(type_.metadata, "Optional[MetaData]")
    assert_type(type_.inherit_schema, bool)
    assert_type(type_.native, bool)
    assert_type(type_.native_enum, bool)
    assert_type(type_.create_constraint, bool)
    assert_type(type_.validate_strings, bool)
    assert_type(type_.values_callable, "Optional[Callable[[Any], Any]]")
    assert type_.name is not None and type_.name.upper() == "C"
    assert type_.metadata is metadata and type_.schema is None
    assert not type_.native_enum and not type_.native
    assert Enum("a").name is None
    assert_type(mysql.SET("a", "b").values, "Tuple[str, ...]")
    assert_type(mysql.SET("a").retrieve_as_bitwise, bool)
    assert mysql.SET("a", "b").values == ("a", "b")


def test_boolean() -> None:
    assert_type(Boolean(name="a").name, "Optional[str]")
    assert_type(Boolean().create_constraint, bool)
    assert Boolean(name="a").name == "a" and not Boolean().create_constraint


def test_pickle_type() -> None:
    assert_type(PickleType(protocol=2).protocol, int)
    assert_type(
        PickleType(comparator=operator.eq).comparator,
        "Optional[Callable[[Any, Any], Any]]",
    )
    assert PickleType(protocol=2).protocol == 2
    comparator = PickleType(comparator=operator.eq).comparator
    assert comparator is not None and comparator(1, 1)


def test_subclass() -> None:
    assert Money().asdecimal
    assert Status("a").native_enum


if TYPE_CHECKING:
    text: str = Numeric(10, 2).precision  # E
    # can be None
    Numeric(10, 2).precision + 1  # E
    Enum("a").name.upper()  # E
    timezone: str = DateTime().timezone  # E
    Enum("a").native_enums  # E
