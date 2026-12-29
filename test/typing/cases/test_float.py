"""`sqlalchemy/sqlalchemy2-stubs#145`: Python type of a value of a Float."""

from decimal import Decimal
from typing import Any
from typing import Optional
from typing import TYPE_CHECKING
from typing import Union

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import FLOAT
from sqlalchemy import Float
from sqlalchemy import Integer
from sqlalchemy import MetaData
from sqlalchemy import Numeric
from sqlalchemy import NUMERIC
from sqlalchemy import REAL
from sqlalchemy import select
from sqlalchemy import Table
from sqlalchemy.dialects import mysql
from sqlalchemy.dialects import postgresql
from sqlalchemy.sql.type_api import TypeEngine
from typing_extensions import assert_type


def float_type(type_: "TypeEngine[float]") -> "TypeEngine[float]":
    return type_


def number_type(
    type_: "TypeEngine[Union[float, Decimal]]",
) -> "TypeEngine[Union[float, Decimal]]":
    return type_


def test_float() -> None:
    assert float_type(Float()).python_type is float
    assert float_type(Float(10)).python_type is float
    assert float_type(Float(asdecimal=False)).python_type is float
    assert_type(Float(), Float)
    assert_type(Column(Float), "Column[Float, None]")
    assert_type(Column("a", Float(10)), "Column[Float, None]")


def test_subclasses() -> None:
    assert float_type(REAL()).python_type is float
    assert float_type(FLOAT()).python_type is float
    assert float_type(postgresql.DOUBLE_PRECISION()).python_type is float
    assert float_type(mysql.FLOAT()).python_type is float
    assert_type(REAL(), REAL)


def test_numeric() -> None:
    assert number_type(Numeric()).python_type is Decimal
    assert number_type(Numeric(10, 2)).python_type is Decimal
    assert number_type(NUMERIC(asdecimal=False)).python_type is float
    assert_type(Column(Numeric), "Column[Numeric, None]")


def test_value() -> None:
    table = Table(
        "a", MetaData(), Column("a", Float), Column("b", Numeric(10, 2))
    )
    engine = create_engine("sqlite://")
    with engine.connect() as connection:
        table.create(connection)
        connection.execute(table.insert().values(a=1.5, b=1))
        row = connection.execute(select(table)).one()
    assert type(row.a) is float
    assert type(row.b) is Decimal


def test_as_decimal() -> None:
    type_: Float = Float(asdecimal=True)
    assert type_.python_type is Decimal


def test_is_numeric() -> None:
    def scale(type_: Numeric) -> Any:
        if isinstance(type_, Float):
            assert_type(type_, Float)
            return None
        return type_.scale

    number: Numeric = Float()
    assert scale(number) is None
    assert scale(REAL()) is None
    assert scale(postgresql.DOUBLE_PRECISION()) is None
    assert scale(mysql.DOUBLE(10, 2)) is None
    assert scale(Numeric(10, 2)) == 2


class Rate(Float):
    def __init__(self, unit: str = "%", **kw: Any) -> None:
        super().__init__(**kw)
        self.unit = unit


def test_subclass_with_arguments() -> None:
    assert Rate(unit="x").unit == "x"
    assert Rate("x", asdecimal=True).asdecimal


if TYPE_CHECKING:

    class Values:
        plain = Column(Float(10), nullable=False)
        exact = Column(Float(asdecimal=True), nullable=False)
        rate = Column(Rate(unit="x"), nullable=False)

    assert_type(Values().plain, float)
    assert_type(Values().exact, Decimal)
    assert_type(Values().rate, float)
    float_type(Numeric())  # E
    float_type(Integer())  # E
    number_type(Float())  # E
    # mypy only looks at __new__(), which accepts the arguments of a subclass
    Float(no_such=1)  # E[pyright,pyrefly]
    Rate(no_such=1, unit=2)  # E
    text: Optional[str] = Float().python_type()  # E
