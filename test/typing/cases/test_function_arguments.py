"""The functions which have the type of their first argument."""

from decimal import Decimal
from typing import Any
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger
from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import Date
from sqlalchemy import DateTime
from sqlalchemy import Float
from sqlalchemy import func
from sqlalchemy import Integer
from sqlalchemy import literal
from sqlalchemy import null
from sqlalchemy import Numeric
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy.sql import ColumnElement
from sqlalchemy.sql.elements import Label
from sqlalchemy.sql.functions import random
from typing_extensions import assert_type

ID = Column("id", Integer)
NAME = Column("name", String(10))


def scalar(expression: Any) -> Any:
    with create_engine("sqlite://").connect() as connection:
        return connection.execute(select(expression)).scalar()


def test_type_of_the_argument() -> None:
    assert_type(func.max(ID).type, Integer)
    assert_type(func.min(ID).type, Integer)
    assert_type(func.sum(ID).type, Integer)
    assert_type(func.coalesce(ID, 1).type, Integer)
    assert_type(func.max(NAME).type, String)
    assert_type(func.coalesce(NAME, "a", "b").type, String)
    assert_type(func.max(ID) + 1, "ColumnElement[Integer]")
    assert_type(func.max(ID).label("a"), "Label[Integer]")
    assert isinstance(func.max(ID).type, Integer)
    assert isinstance(func.coalesce(NAME, "a").type, String)
    assert scalar(func.coalesce(null(), 2)) == 2
    assert scalar(func.max(literal(1), literal(3))) == 3


def test_other_type() -> None:
    assert_type(func.max(ID, type_=Float).type, Float)
    assert_type(func.min(ID, type_=Float()).type, Float)
    assert_type(func.sum(ID, type_=Float).type, Float)
    assert_type(func.coalesce(ID, 1, type_=Float).type, Float)
    assert_type(func.count(ID, type_=BigInteger).type, BigInteger)
    assert_type(func.now(type_=Date).type, Date)
    assert_type(func.concat("a", "b").type, String)
    assert_type(func.char_length("a").type, Integer)
    assert_type(func.current_timestamp().type, DateTime)
    assert_type(func.current_date().type, Date)
    assert_type(func.random(), "random[Any]")
    assert isinstance(func.sum(ID, type_=Float).type, Float)
    assert isinstance(func.now(type_=Date).type, Date)


def test_numbers() -> None:
    price = Column("price", Numeric(10, 2))
    assert_type(price + 1, "ColumnElement[Numeric]")
    assert_type(price * Decimal("1.5"), "ColumnElement[Numeric]")
    assert_type(price + price, "ColumnElement[Numeric]")
    assert_type(ID + Decimal("1.5"), "ColumnElement[Any]")
    assert_type(ID * 1.5, "ColumnElement[Any]")
    assert_type(ID + ID, "ColumnElement[Integer]")
    assert_type(NAME + NAME, "ColumnElement[String]")


if TYPE_CHECKING:
    func.max(NAME).type.precision  # E
    func.count(ID, type_=1)  # E
