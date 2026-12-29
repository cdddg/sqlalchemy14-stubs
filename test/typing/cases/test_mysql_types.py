"""The Python types of the numbers and SET of MySQL, and NUMBER of Oracle."""

from decimal import Decimal
from typing import Any
from typing import Set
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import Numeric
from sqlalchemy.dialects import mysql
from sqlalchemy.dialects import oracle
from typing_extensions import assert_type


class Values:
    double = Column(mysql.DOUBLE(10, 2), nullable=False)
    double_class = Column(mysql.DOUBLE, nullable=False)
    double_float = Column(mysql.DOUBLE(asdecimal=False), nullable=False)
    real = Column(mysql.REAL(precision=10, scale=2), nullable=False)
    real_float = Column(mysql.REAL(asdecimal=False), nullable=False)
    float_ = Column(mysql.FLOAT(10, 2), nullable=False)
    float_decimal = Column(mysql.FLOAT(asdecimal=True), nullable=False)
    letters = Column(mysql.SET("a", "b"), nullable=False)
    number = Column(oracle.NUMBER, nullable=False)
    number_scale = Column(oracle.NUMBER(10, 2), nullable=False)


def loaded(type_: Any, value: Any) -> Any:
    dialect: Any = mysql.dialect()
    process = type_.result_processor(dialect, None)
    return process(value) if process else value


def test_runtime() -> None:
    assert isinstance(loaded(mysql.DOUBLE(), 1.5), Decimal)
    assert isinstance(loaded(mysql.DOUBLE(asdecimal=False), 1.5), float)
    assert isinstance(loaded(mysql.REAL(), 1.5), Decimal)
    assert isinstance(loaded(mysql.FLOAT(), 1.5), float)
    assert isinstance(loaded(mysql.FLOAT(asdecimal=True), 1.5), Decimal)
    assert loaded(mysql.SET("a", "b"), "a,b") == {"a", "b"}
    assert not oracle.NUMBER(10).asdecimal
    assert oracle.NUMBER(10, 2).asdecimal


def test_arguments() -> None:
    assert mysql.DOUBLE(22, 6, unsigned=True).scale == 6
    assert mysql.REAL(unsigned=True, zerofill=True).unsigned
    assert mysql.FLOAT(precision=10, scale=2).precision == 10
    assert_type(mysql.DOUBLE(10, 2), mysql.DOUBLE)
    assert_type(mysql.FLOAT(10, 2), mysql.FLOAT)
    assert_type(oracle.NUMBER(10, asdecimal=False), oracle.NUMBER)
    double: mysql.DOUBLE = mysql.DOUBLE(asdecimal=False)
    assert isinstance(double, Numeric)


if TYPE_CHECKING:
    assert_type(Values().double, Decimal)
    assert_type(Values().double_class, Decimal)
    assert_type(Values().double_float, float)
    assert_type(Values().real, Decimal)
    assert_type(Values().real_float, float)
    assert_type(Values().float_, float)
    assert_type(Values().float_decimal, Decimal)
    assert_type(Values().letters, Set[str])
    assert_type(Values().number, Any)
    assert_type(Values().number_scale, Any)
    Values().letters.upper()  # E
    wrong: float = Values().double  # E
    mysql.DOUBLE(1, 2, True, 4)  # E
