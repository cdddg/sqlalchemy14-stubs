"""The Python type of a Numeric depends on asdecimal."""

from decimal import Decimal
from typing import Any
from typing import Optional
from typing import TYPE_CHECKING
from typing import Union

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import DECIMAL
from sqlalchemy import insert
from sqlalchemy import MetaData
from sqlalchemy import NUMERIC
from sqlalchemy import Numeric
from sqlalchemy import select
from sqlalchemy import Table
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Session
from typing_extensions import assert_type

exact = Column("exact", Numeric(10, 2))
by_class = Column("by_class", Numeric)
number = Column("number", Numeric(asdecimal=False))
decimal = Column("decimal", DECIMAL(10, 2), nullable=False)
item = Table("item", MetaData(), exact, by_class, number, decimal)


def test_values() -> None:
    engine = create_engine("sqlite://")
    item.create(engine)
    with Session(engine) as session:
        row = dict(exact=1.5, by_class=1.5, number=1.5, decimal=1.5)
        session.execute(insert(item).values(**row))
        first = session.execute(select(exact)).scalar_one()
        assert_type(first, Optional[Decimal])
        assert isinstance(first, Decimal)
        second = session.execute(select(by_class)).scalar_one()
        assert_type(second, Optional[Decimal])
        assert isinstance(second, Decimal)
        third = session.execute(select(number)).scalar_one()
        assert_type(third, Optional[float])
        assert isinstance(third, float)
        fourth = session.execute(select(decimal)).scalar_one()
        assert_type(fourth, Decimal)
        assert isinstance(fourth, Decimal)


def test_asdecimal() -> None:
    assert Numeric(10, 2).asdecimal
    assert not Numeric(10, 2, asdecimal=False).asdecimal
    assert not Numeric(10, 2, None, False).asdecimal
    assert not mysql.DECIMAL(10, 2, False).asdecimal
    unsigned = mysql.NUMERIC(asdecimal=False, unsigned=True)
    assert unsigned.unsigned and not unsigned.asdecimal


def test_annotation() -> None:
    # the annotation does not depend on asdecimal
    first: "Column[Numeric]" = Column(Numeric(10, 2))
    second: "Column[Numeric]" = Column(Numeric(asdecimal=False))
    third: "Column[DECIMAL]" = Column(DECIMAL(asdecimal=False))
    assert isinstance(first.type, Numeric)
    assert isinstance(second.type, Numeric)
    assert isinstance(third.type, DECIMAL)


class Price(Numeric):
    def __init__(self, currency: str = "EUR", **kw: Any) -> None:
        super().__init__(**kw)
        self.currency = currency


def test_subclass_with_arguments() -> None:
    assert Price(currency="USD", precision=10).currency == "USD"
    assert Price("USD").currency == "USD"


if TYPE_CHECKING:

    class Money(Numeric):
        pass

    flag = bool(item)

    class Values:
        exact = Column(Numeric(10, 2, asdecimal=True), nullable=False)
        by_class = Column(DECIMAL, nullable=False)
        subclass = Column(Money(10, 2), nullable=False)
        price = Column(Price(currency="USD"), nullable=False)
        mysql_exact = Column(mysql.DECIMAL(10, 2), nullable=False)
        keyword = Column(Numeric(10, 2, asdecimal=False), nullable=False)
        positional = Column(Numeric(10, 2, None, False), nullable=False)
        decimal = Column(DECIMAL(asdecimal=False), nullable=False)
        numeric = Column(NUMERIC(asdecimal=False), nullable=False)
        mysql_float = Column(mysql.DECIMAL(10, 2, False), nullable=False)
        unknown = Column(Numeric(asdecimal=flag), nullable=False)

    assert_type(Values().exact, Decimal)
    assert_type(Values().by_class, Decimal)
    assert_type(Values().subclass, Decimal)
    assert_type(Values().price, Decimal)
    assert_type(Values().mysql_exact, Decimal)
    assert_type(Values().keyword, float)
    assert_type(Values().positional, float)
    assert_type(Values().decimal, float)
    assert_type(Values().numeric, float)
    assert_type(Values().mysql_float, float)
    assert_type(Values().unknown, Union[float, Decimal])
    # mypy only looks at __new__(), which accepts the arguments of a subclass
    Numeric(asdecimal="no")  # E[pyright,pyrefly]
    Numeric(no_such=1)  # E[pyright,pyrefly]
    wrong: float = Values().exact  # E
