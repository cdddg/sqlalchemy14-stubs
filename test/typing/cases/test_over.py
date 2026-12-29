"""Arguments of FunctionElement.over() and create_engine()."""

from typing import List
from typing import TYPE_CHECKING

from sqlalchemy import column
from sqlalchemy import create_engine
from sqlalchemy import func
from sqlalchemy import Integer
from sqlalchemy import over
from sqlalchemy.engine import Engine
from sqlalchemy.sql.elements import ColumnElement
from sqlalchemy.sql.elements import Over
from typing_extensions import assert_type


def test_one_expression() -> None:
    item = func.rank().over(partition_by=column("a"), order_by="b")
    assert_type(item, "Over[Integer]")
    assert str(item) == "rank() OVER (PARTITION BY a ORDER BY b)"
    assert isinstance(item, Over)


def test_sequence() -> None:
    expected = "rank() OVER (PARTITION BY a, b ORDER BY c DESC)"
    item = func.rank().over(
        partition_by=[column("a"), column("b")], order_by=[column("c").desc()]
    )
    assert str(item) == expected
    item = func.rank().over(
        partition_by=(column("a"), "b"), order_by=(column("c").desc(),)
    )
    assert str(item) == expected
    columns: "List[ColumnElement[Integer]]" = [column("a", Integer)]
    assert "PARTITION BY a" in str(func.rank().over(partition_by=columns))


def test_over_function() -> None:
    first = over(func.rank(), partition_by=column("a"), order_by="b")
    assert str(first) == "rank() OVER (PARTITION BY a ORDER BY b)"
    second = over(func.rank(), partition_by=[column("a"), "b"])
    assert str(second) == "rank() OVER (PARTITION BY a, b)"


def test_future_engine() -> None:
    assert_type(create_engine("sqlite://"), Engine)
    engine = create_engine("sqlite://", future=True)
    assert engine.dialect.name == "sqlite"


if TYPE_CHECKING:
    func.rank().over(partition_by=1)  # E
    func.rank().over(order_by=[1])  # E
    over(func.rank(), partition_by=1)  # E
    over(func.rank(), order_by=[1])  # E
