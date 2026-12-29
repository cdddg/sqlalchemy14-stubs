"""Arguments of FunctionElement.over() and create_engine()."""

from typing import List
from typing import TYPE_CHECKING

from sqlalchemy import column
from sqlalchemy import create_engine
from sqlalchemy import func
from sqlalchemy import Integer
from sqlalchemy.engine import Engine
from sqlalchemy.sql.elements import ColumnElement
from sqlalchemy.sql.elements import Over
from typing_extensions import assert_type


def test_one_expression() -> None:
    over = func.rank().over(partition_by=column("a"), order_by="b")
    assert_type(over, "Over[Integer]")
    assert str(over) == "rank() OVER (PARTITION BY a ORDER BY b)"
    assert isinstance(over, Over)


def test_sequence() -> None:
    expected = "rank() OVER (PARTITION BY a, b ORDER BY c DESC)"
    over = func.rank().over(
        partition_by=[column("a"), column("b")], order_by=[column("c").desc()]
    )
    assert str(over) == expected
    over = func.rank().over(
        partition_by=(column("a"), "b"), order_by=(column("c").desc(),)
    )
    assert str(over) == expected
    columns: "List[ColumnElement[Integer]]" = [column("a", Integer)]
    assert "PARTITION BY a" in str(func.rank().over(partition_by=columns))


def test_future_engine() -> None:
    assert_type(create_engine("sqlite://"), Engine)
    engine = create_engine("sqlite://", future=True)
    assert engine.dialect.name == "sqlite"


if TYPE_CHECKING:
    func.rank().over(partition_by=1)  # E
    func.rank().over(order_by=[1])  # E
