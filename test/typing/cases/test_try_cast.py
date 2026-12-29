"""try_cast() of SQL Server and the function to sort an Enum."""

from typing import TYPE_CHECKING

from sqlalchemy import column
from sqlalchemy import Enum
from sqlalchemy import Integer
from sqlalchemy import Numeric
from sqlalchemy import select
from sqlalchemy.dialects.mssql import pyodbc
from sqlalchemy.dialects.mssql import try_cast
from sqlalchemy.dialects.mssql.base import TryCast
from sqlalchemy.sql.elements import Cast
from typing_extensions import assert_type


def test_try_cast() -> None:
    by_class = try_cast(column("a"), Integer)
    assert_type(by_class, "TryCast[Integer]")
    assert isinstance(by_class, TryCast)
    assert isinstance(by_class, Cast)
    by_instance = try_cast("1.5", Numeric(10, 4))
    assert_type(by_instance, "TryCast[Numeric]")
    statement = select(by_class).compile(dialect=pyodbc.dialect())
    assert "TRY_CAST (a AS INTEGER)" in str(statement)


def test_sort_key_function() -> None:
    enum = Enum("b", "a")
    assert sorted(["b", "a"], key=enum.sort_key_function) == ["a", "b"]


if TYPE_CHECKING:
    try_cast(column("a"))  # E
    try_cast(column("a"), int)  # E
