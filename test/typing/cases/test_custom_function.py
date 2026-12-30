"""A function or an expression with its own type, and the methods of a function."""

from datetime import datetime
from typing import Any
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import DateTime
from sqlalchemy import func
from sqlalchemy import Integer
from sqlalchemy import MetaData
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy import Table
from sqlalchemy import tuple_
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.sql.expression import ColumnElement
from sqlalchemy.sql.functions import FunctionElement
from sqlalchemy.sql.functions import GenericFunction
from sqlalchemy.sql.functions import ScalarFunctionColumn
from typing_extensions import assert_type

table = Table(
    "t", MetaData(), Column("id", Integer), Column("name", String(10))
)
number: "Column[Integer, None]" = Column("number", Integer)
name: "Column[String, None]" = Column("name", String)


# mypy --strict wants a type argument, the type is also correct without it
class last_login(GenericFunction):  # E[mypy,mypy-plugin]
    type = DateTime()
    inherit_cache = True


class typed_login(GenericFunction[DateTime]):
    type = DateTime()
    inherit_cache = True


class utcnow(FunctionElement):  # E[mypy,mypy-plugin]
    type = DateTime()
    name = "utcnow"
    inherit_cache = True


class stamp(ColumnElement):  # E[mypy,mypy-plugin]
    type = DateTime()
    inherit_cache = True


def compile_utcnow(element: Any, compiler: Any, **kw: Any) -> str:
    return "'2020-01-01 00:00:00.000000'"


compiles(utcnow)(compile_utcnow)


def test_type() -> None:
    kinds = [last_login(1).type, utcnow().type, stamp().type]
    assert [type(kind) for kind in kinds] == [DateTime] * 3
    assert_type(typed_login(1), typed_login)
    assert_type(typed_login().type, DateTime)
    assert str(select(typed_login(number))).startswith("SELECT typed_login(")


def test_value() -> None:
    with create_engine("sqlite://").connect() as connection:
        value = connection.execute(select(utcnow())).scalar()
    assert value == datetime(2020, 1, 1)


def test_generic_function_type() -> None:
    assert_type(GenericFunction("x", type_=Integer).type, Integer)
    assert isinstance(GenericFunction("x", type_=Integer).type, Integer)
    assert_type(func.count(number).type, Integer)
    assert isinstance(func.count(number).type, Integer)


def test_scalar_table_valued() -> None:
    column = func.items("x").scalar_table_valued("id", Integer)
    assert_type(column, ScalarFunctionColumn[Integer])
    assert isinstance(column.type, Integer)
    column = func.items("x").scalar_table_valued("id", Integer())
    assert_type(column.type, Integer)


def test_alias() -> None:
    alias = func.items(table.c.id).alias("i", joins_implicitly=True)
    assert str(select(table.c.name, alias.column)).endswith("AS i")


def test_tuple() -> None:
    pair = tuple_(number, name)
    assert str(pair.in_([(1, "a")])).startswith("(number, name) IN")
    with_value = tuple_(number, 5)
    assert str(with_value > tuple_(1, 2)).startswith("(number, :")


if TYPE_CHECKING:

    class wrong(GenericFunction[DateTime]):
        type = String()  # E

    func.items().scalar_table_valued("id", 5)  # E
    func.items().alias("i", joins_implicitly="yes")  # E
