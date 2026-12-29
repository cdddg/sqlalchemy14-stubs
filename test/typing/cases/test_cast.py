"""`sqlalchemy/sqlalchemy2-stubs#115`: type parameters of Cast."""

from typing import Dict
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger
from sqlalchemy import cast
from sqlalchemy import column
from sqlalchemy import Float
from sqlalchemy import func
from sqlalchemy import Integer
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy import type_coerce
from sqlalchemy.sql.elements import Cast
from sqlalchemy.sql.elements import ClauseElement
from sqlalchemy.sql.elements import TypeCoerce
from typing_extensions import assert_type


def test_one_type_parameter() -> None:
    payload: Dict[str, Cast[Float]] = {"a": cast(column("a"), Float)}
    assert isinstance(payload["a"].type, Float)
    coerced: "TypeCoerce[Float]" = type_coerce(column("a"), Float)
    assert isinstance(coerced.type, Float)


def test_expression() -> None:
    expr = cast(column("a", String), Integer)
    assert_type(expr, "Cast[Integer]")
    assert_type(expr.type, Integer)
    assert_type(expr.clause, ClauseElement)
    assert str(expr) == "CAST(a AS INTEGER)"
    assert_type(cast(column("a"), String(50)), "Cast[String]")


def test_python_value() -> None:
    expr = cast(1, BigInteger)
    assert_type(expr, "Cast[BigInteger]")
    assert str(expr) == "CAST(:param_1 AS BIGINT)"
    assert str(cast(None, Integer)) == "CAST(NULL AS INTEGER)"
    assert_type(type_coerce("a", String), "TypeCoerce[String]")
    assert str(select(func.my_lock(cast(1, BigInteger))))


def test_method() -> None:
    expr = column("a", String).cast(Integer)
    assert_type(expr, "Cast[Integer]")
    assert str(expr + 1) == "CAST(a AS INTEGER) + :param_1"


if TYPE_CHECKING:
    cast(column("a"))  # E
    cast(column("a"), "integer")  # E
    cast(column("a"), int)  # E
    type_coerce(1)  # E
    type_coerce(1, int)  # E
    wrong: Cast[Integer] = cast(column("a"), String)  # E
