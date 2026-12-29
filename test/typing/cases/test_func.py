"""`sqlalchemy/sqlalchemy2-stubs#94`: type of the functions of func."""

from typing import Any
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import column
from sqlalchemy import DateTime
from sqlalchemy import func
from sqlalchemy import Integer
from sqlalchemy import Numeric
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy.sql import functions
from sqlalchemy.sql.sqltypes import NullType
from typing_extensions import assert_type


def test_same_type_as_functions() -> None:
    assert_type(functions.now(), "functions.now[DateTime]")
    assert_type(func.now(), "functions.now[DateTime]")
    assert isinstance(func.now(), functions.now)
    assert isinstance(func.now().type, DateTime)


def test_known_functions() -> None:
    assert_type(func.count(), "functions.count[Integer]")
    assert_type(func.count(column("a")), "functions.count[Integer]")
    assert_type(func.concat("a", "b"), "functions.concat[String]")
    assert_type(func.char_length("a"), "functions.char_length[Integer]")
    assert_type(func.rank(), "functions.rank[Integer]")
    assert_type(
        func.current_timestamp(), "functions.current_timestamp[DateTime]"
    )
    assert isinstance(func.count(), functions.count)
    assert isinstance(func.concat("a", "b").type, String)


def test_every_name_is_registered() -> None:
    a = column("a", Integer)
    assert isinstance(func.array_agg(a), functions.array_agg)
    assert isinstance(func.coalesce(a, 1), functions.coalesce)
    assert isinstance(func.cube(a), functions.cube)
    assert isinstance(func.cume_dist(), functions.cume_dist)
    assert isinstance(func.current_date(), functions.current_date)
    assert isinstance(func.current_time(), functions.current_time)
    assert isinstance(func.current_user(), functions.current_user)
    assert isinstance(func.dense_rank(), functions.dense_rank)
    assert isinstance(func.grouping_sets(a), functions.grouping_sets)
    assert isinstance(func.localtime(), functions.localtime)
    assert isinstance(func.localtimestamp(), functions.localtimestamp)
    assert isinstance(func.max(a), functions.max)
    assert isinstance(func.min(a), functions.min)
    assert isinstance(func.mode(), functions.mode)
    assert isinstance(func.percent_rank(), functions.percent_rank)
    assert isinstance(func.percentile_cont(0.5), functions.percentile_cont)
    assert isinstance(func.percentile_disc(0.5), functions.percentile_disc)
    assert isinstance(func.random(), functions.random)
    assert isinstance(func.rollup(a), functions.rollup)
    assert isinstance(func.session_user(), functions.session_user)
    assert isinstance(func.sum(a), functions.sum)
    assert isinstance(func.sysdate(), functions.sysdate)
    assert isinstance(func.user(), functions.user)


def test_explicit_type() -> None:
    assert_type(func.count(type_=Numeric), "functions.count[Numeric]")
    assert_type(func.lower("a", type_=String), "functions.Function[String]")
    assert isinstance(func.lower("a", type_=String).type, String)


def test_type_of_the_arguments() -> None:
    number, name = column("a", Integer), column("a", String)
    assert_type(func.sum(number), "functions.sum[Integer]")
    assert_type(func.max(name), "functions.max[String]")
    assert_type(func.min(name), "functions.min[String]")
    assert_type(func.coalesce(number, 0), "functions.coalesce[Integer]")
    total: Any = func.sum(number).type
    assert isinstance(total, Integer)
    assert isinstance(func.max(name).type, String)
    assert_type(func.max(number, type_=Numeric), "functions.max[Numeric]")


def test_unknown_type_of_the_arguments() -> None:
    # a variable needs no annotation
    first = func.coalesce(column("a"), 1)
    assert_type(first, "functions.coalesce[Any]")
    value: Any = first.type
    assert isinstance(value, Integer)
    assert str(first) == "coalesce(a, :coalesce_1)"
    assert_type(func.sum(1), "functions.sum[Any]")


def test_other_functions() -> None:
    assert_type(func.lower("a"), "functions.Function[NullType]")
    assert_type(func.my_schema.my_function(), "functions.Function[NullType]")
    # a function of another schema is not the function of SQLAlchemy
    assert_type(func.my_schema.now(), "functions.Function[NullType]")
    assert str(func.my_schema.now()) == "my_schema.now()"
    assert isinstance(func.my_schema.now().type, NullType)


def test_use() -> None:
    assert str(select(func.count()).order_by(func.max(column("a")).desc()))
    assert Column(DateTime, server_default=func.now()).server_default
    over = func.rank().over(order_by=column("a"))
    assert str(over) == "rank() OVER (ORDER BY a)"
    assert str(func.count().filter(column("a") > 1))


if TYPE_CHECKING:
    func.count(1, 2)  # E
    func.char_length()  # E
    number: functions.Function[Integer] = func.now()  # E
