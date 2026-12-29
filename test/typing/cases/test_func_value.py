"""select() with a function whose value is known."""

from datetime import timedelta
from decimal import Decimal
from typing import Any
from typing import List
from typing import Optional
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import DateTime
from sqlalchemy import Float
from sqlalchemy import func
from sqlalchemy import Integer
from sqlalchemy import Interval
from sqlalchemy import MetaData
from sqlalchemy import Numeric
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy import Table
from sqlalchemy.orm import registry
from sqlalchemy.orm import Session
from sqlalchemy.sql import functions
from typing_extensions import assert_type

reg: registry = registry()

# not attributes of a class, so the mypy plugin does not change them
number = Column("id", Integer, primary_key=True)
name = Column("name", String)


@reg.mapped
class Item:
    __tablename__ = "item"
    id = Column(Integer, primary_key=True)
    name = Column(String)


def new_session(rows: int) -> Session:
    engine = create_engine("sqlite://")
    reg.metadata.create_all(engine)
    session = Session(engine)
    for _ in range(rows):
        session.add(Item())
    session.flush()
    return session


def test_count() -> None:
    with new_session(rows=2) as session:
        count = session.execute(select(func.count(Item.id))).scalar_one()
        assert_type(count, int)
        assert count + 1 == 3
        stmt = select(func.count()).select_from(Item)
        assert_type(session.scalar(stmt), Optional[int])
        assert session.scalar(stmt) == 2
    with new_session(rows=0) as session:
        assert session.execute(select(func.count(Item.id))).scalar_one() == 0


def test_no_rows() -> None:
    with new_session(rows=0) as session:
        for function in (func.max(number), func.min(number), func.sum(number)):
            stmt = select(function).select_from(Item)
            assert session.execute(stmt).scalar_one() is None
        largest = session.execute(
            select(func.max(number)).select_from(Item)
        ).scalar_one()
        assert_type(largest, Optional[int])
        smallest = session.execute(
            select(func.min(name)).select_from(Item)
        ).scalar_one()
        assert_type(smallest, Optional[str])
        total = session.execute(
            select(func.sum(number)).select_from(Item)
        ).scalar_one()
        assert_type(total, Optional[int])


def test_rows() -> None:
    with new_session(rows=2) as session:
        stmt = select(func.max(number)).select_from(Item).group_by(Item.id)
        assert_type(session.scalars(stmt).all(), List[Optional[int]])
        assert session.scalars(stmt).all() == [1, 2]


def test_coalesce() -> None:
    with new_session(rows=0) as session:
        first = select(func.coalesce(number, 0)).select_from(Item)
        assert_type(session.scalars(first).all(), List[int])
        total = select(func.coalesce(func.sum(Item.id), 0))
        value: int = session.execute(total).scalar_one()
        assert value == 0


def test_coalesce_columns() -> None:
    # the other column can be NULL as well
    with new_session(rows=1) as session:
        stmt = select(func.coalesce(name, Item.name)).select_from(Item)
        # the plugin does not tell if the column of a class can be NULL
        assert_type(session.execute(stmt).scalar_one(), Any)  # E[mypy-plugin]
        assert session.execute(stmt).scalar_one() is None
    assert_type(func.coalesce(name, None), "functions.coalesce[Any]")
    # but not with nullable=False
    title = Column("title", String, nullable=False)
    assert_type(func.coalesce(name, title), "functions.coalesce[String]")
    assert_type(func.coalesce(name, title, name), "functions.coalesce[String]")


def test_expressions() -> None:
    price = Column("price", Numeric(10, 2))
    rate = Column("rate", Float)
    # an integer on the right side, or a number for a Numeric
    assert_type(func.max(number + 1), "functions.max[Integer]")
    assert_type(func.max(number * number), "functions.max[Integer]")
    assert_type(func.max(name + "x"), "functions.max[String]")
    assert_type(func.max(price * number), "functions.max[Numeric]")
    assert_type(func.max(price / 2), "functions.max[Numeric]")
    assert_type(func.max(2 * price), "functions.max[Numeric]")
    assert_type(func.max(price * Decimal(2)), "functions.max[Numeric]")
    assert_type(func.max(1 - rate), "functions.max[Float]")
    assert_type(func.max(rate * 1.5), "functions.max[Float]")
    assert isinstance(func.max(number + 1).type, Integer)
    assert isinstance(func.max(number * number).type, Integer)
    assert isinstance(func.max(name + "x").type, String)
    assert type(func.max(price * number).type) is Numeric
    assert type(func.max(price / 2).type) is Numeric
    assert type(func.max(2 * price).type) is Numeric
    assert type(func.max(price * Decimal(2)).type) is Numeric
    assert isinstance(func.max(1 - rate).type, Float)
    assert isinstance(func.max(rate * 1.5).type, Float)


def test_expressions_of_two_columns() -> None:
    price = Column("price", Numeric(10, 2))
    rate = Column("rate", Float)
    assert_type(func.max(number * price), "functions.max[Numeric]")
    assert_type(func.max(price - price), "functions.max[Numeric]")
    assert_type(func.max(number / price), "functions.max[Numeric]")
    assert_type(
        func.max(price * number * (1 - price)), "functions.max[Numeric]"
    )
    assert_type(func.max(number * rate), "functions.max[Float]")
    assert_type(func.max(price * rate), "functions.max[Float]")
    assert_type(func.max(rate / rate), "functions.max[Float]")
    assert_type(func.max(name + " " + name), "functions.max[String]")
    assert type(func.max(number * price).type) is Numeric
    assert type(func.max(price - price).type) is Numeric
    assert type(func.max(number / price).type) is Numeric
    assert type(func.max(price * number * (1 - price)).type) is Numeric
    assert isinstance(func.max(number * rate).type, Float)
    assert isinstance(func.max(price * rate).type, Float)
    assert isinstance(func.max(rate / rate).type, Float)
    assert isinstance(func.max(name + " " + name).type, String)


def test_expressions_of_other_types() -> None:
    # the result has another type than the left side
    price = Column("price", Numeric(10, 2))
    rate = Column("rate", Float)
    start = Column("start", DateTime)
    end = Column("end", DateTime)
    assert_type(func.max(end - start), "functions.max[Any]")
    assert_type(func.max(number * 1.5), "functions.max[Any]")
    assert isinstance(func.max(end - start).type, Interval)
    assert isinstance(func.max(number * 1.5).type, Float)
    # nothing is known about one side
    assert_type(func.max((end - start) * price), "functions.max[Any]")
    assert_type(func.max(price * (end - start)), "functions.max[Any]")
    assert_type(func.max(end + (end - start)), "functions.max[Any]")
    assert_type(func.max(rate * price), "functions.max[Any]")
    # a Decimal with MySQL
    assert_type(func.max(number / 2), "functions.max[Any]")
    assert_type(func.max(number / number), "functions.max[Any]")


def test_value_of_expression() -> None:
    price = Column("price", Numeric(10, 2))
    sale = Table("sale", MetaData(), number.copy(), price)
    engine = create_engine("sqlite://")
    with Session(engine) as session:
        sale.create(session.connection())
        session.execute(sale.insert().values(id=2, price=Decimal("1.5")))
        double = session.execute(select(func.sum(price * 2))).scalar_one()
        assert_type(double, Optional[Decimal])
        assert double == Decimal("3")
        total = select(func.sum(number * price))
        value = session.execute(total).scalar_one()
        assert_type(value, Optional[Decimal])
        assert value == Decimal("3") and isinstance(value, Decimal)


def test_other_functions() -> None:
    with new_session(rows=0) as session:
        lower = session.execute(select(func.lower("A"))).scalar_one()
        assert_type(lower, Any)
        assert lower == "a"


if TYPE_CHECKING:
    session = new_session(rows=0)
    first = Column("first", DateTime)
    longest: Optional[timedelta] = session.execute(
        select(func.max(first - first))
    ).scalar_one()
    session.execute(select(func.max(number))).scalar_one() + 1  # E
    text: str = session.execute(select(func.count())).scalar_one()  # E
    session.execute(select(func.count())).scalar_one().no_such_method()  # E
