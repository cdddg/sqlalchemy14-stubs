"""Every operator of a column."""

from typing import Any
from typing import TYPE_CHECKING

from sqlalchemy import and_
from sqlalchemy import asc
from sqlalchemy import between
from sqlalchemy import Boolean
from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import desc
from sqlalchemy import Integer
from sqlalchemy import not_
from sqlalchemy import nulls_first
from sqlalchemy import nulls_last
from sqlalchemy import or_
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy import text
from sqlalchemy.sql import ColumnElement
from sqlalchemy.sql.elements import BooleanClauseList
from sqlalchemy.sql.elements import UnaryExpression
from sqlalchemy.sql.sqltypes import NullType
from typing_extensions import assert_type

ID: "Column[Integer]" = Column("id", Integer)
NAME: "Column[String]" = Column("name", String(10))


def value(expression: Any) -> Any:
    """The value of the expression for a row with the id 7 and the name Ab."""
    stmt = select(expression).select_from(text("(SELECT 7 id, 'Ab' name)"))
    with create_engine("sqlite://").connect() as connection:
        return connection.execute(stmt).scalar()


def test_comparisons() -> None:
    assert_type(ID == 7, "ColumnElement[Boolean]")
    assert_type(ID != 7, "ColumnElement[Boolean]")
    assert_type(ID < 7, "ColumnElement[Boolean]")
    assert_type(ID <= 7, "ColumnElement[Boolean]")
    assert_type(ID > 7, "ColumnElement[Boolean]")
    assert_type(ID >= 7, "ColumnElement[Boolean]")
    assert_type(ID.between(1, 7, symmetric=False), "ColumnElement[Boolean]")
    assert_type(ID.in_([1, 7]), "ColumnElement[Boolean]")
    assert_type(ID.not_in([1, 7]), "ColumnElement[Boolean]")
    assert_type(ID.notin_([1, 7]), "ColumnElement[Boolean]")
    assert_type(ID.is_(None), "ColumnElement[Boolean]")
    assert_type(ID.is_not(None), "ColumnElement[Boolean]")
    assert_type(ID.isnot(None), "ColumnElement[Boolean]")
    assert_type(ID.is_distinct_from(7), "ColumnElement[Boolean]")
    assert_type(ID.is_not_distinct_from(7), "ColumnElement[Boolean]")
    assert value(ID == 7) and value(ID <= 7) and value(ID >= 7)
    assert not (value(ID != 7) or value(ID < 7) or value(ID > 7))
    assert value(ID.between(1, 7)) and value(ID.in_([1, 7]))
    assert value(ID.is_not(None)) and not value(ID.is_(None))
    assert value(ID.is_not_distinct_from(7))


def test_strings() -> None:
    assert_type(NAME.like("a%", escape="/"), "ColumnElement[Boolean]")
    assert_type(NAME.not_like("a%"), "ColumnElement[Boolean]")
    assert_type(NAME.ilike("a%"), "ColumnElement[Boolean]")
    assert_type(NAME.not_ilike("a%"), "ColumnElement[Boolean]")
    assert_type(
        NAME.startswith("A", autoescape=True), "ColumnElement[Boolean]"
    )
    assert_type(NAME.endswith("b"), "ColumnElement[Boolean]")
    assert_type(NAME.contains("b"), "ColumnElement[Boolean]")
    assert_type(NAME.match("a"), "ColumnElement[Boolean]")
    assert_type(NAME.regexp_match("a", flags="i"), "ColumnElement[Boolean]")
    assert_type(NAME.regexp_replace("a", "b"), "ColumnElement[String]")
    assert_type(NAME.collate("NOCASE"), "ColumnElement[String]")
    assert_type(NAME.concat("c"), "ColumnElement[String]")
    assert_type(NAME + "c", "ColumnElement[String]")
    assert_type("c" + NAME, "ColumnElement[String]")
    assert value(NAME.like("A%")) and value(NAME.ilike("aB"))
    assert value(NAME.startswith("A")) and value(NAME.endswith("b"))
    assert value(NAME.contains("b")) and not value(NAME.not_like("A%"))
    assert value(NAME + "c") == value(NAME.concat("c")) == "Abc"
    assert value("c" + NAME) == "cAb"


def test_numbers() -> None:
    assert_type(ID + 1, "ColumnElement[Integer]")
    assert_type(ID - 1, "ColumnElement[Integer]")
    assert_type(ID * 2, "ColumnElement[Integer]")
    assert_type(ID / 2, "ColumnElement[Any]")
    assert_type(ID % 2, "ColumnElement[Integer]")
    assert_type(1 + ID, "ColumnElement[Integer]")
    assert_type(1 - ID, "ColumnElement[Integer]")
    assert_type(2 * ID, "ColumnElement[Integer]")
    assert_type(2 / ID, "ColumnElement[Any]")
    assert_type(2 % ID, "ColumnElement[Any]")
    assert_type(-ID, "ColumnElement[Integer]")
    assert [value(ID + 1), value(ID - 1), value(ID * 2)] == [8, 6, 14]
    assert [value(1 + ID), value(1 - ID), value(2 * ID)] == [8, -6, 14]
    assert [value(ID % 2), value(9 % ID), value(-ID)] == [1, 2, -7]


def test_boolean() -> None:
    assert_type((ID > 1) & (ID < 9), "ColumnElement[Boolean]")
    assert_type((ID > 1) | (ID < 9), "ColumnElement[Boolean]")
    assert_type(~(ID > 1), "ColumnElement[Boolean]")
    assert_type(
        and_(ID > 1, ID < 9), "BooleanClauseList[ColumnElement[Boolean]]"
    )
    assert_type(
        or_(ID > 1, ID < 9), "BooleanClauseList[ColumnElement[Boolean]]"
    )
    assert_type(not_(ID > 1), "ColumnElement[Boolean]")
    assert_type(not_(and_(ID > 1, ID < 9)), "ColumnElement[Boolean]")
    assert_type(not_(ID.in_([1])), "ColumnElement[Boolean]")
    assert value((ID > 1) & (ID < 9)) and value((ID > 9) | (ID < 9))
    assert not value(~(ID > 1)) and not value(not_(ID > 1))
    # they can be put in the same list
    conditions = [ID > 1, NAME == "Ab"]
    conditions.append(not_(ID == 1))
    conditions.append(~(ID == 1))
    assert value(and_(*conditions))


def test_order() -> None:
    assert_type(ID.asc(), "ColumnElement[NullType]")
    assert_type(ID.desc(), "ColumnElement[NullType]")
    assert_type(ID.desc().nulls_first(), "ColumnElement[NullType]")
    assert_type(ID.desc().nulls_last(), "ColumnElement[NullType]")
    assert_type(ID.distinct(), "ColumnElement[Integer]")
    assert_type(asc(ID), "UnaryExpression[NullType]")
    assert_type(desc(ID), "UnaryExpression[NullType]")
    assert_type(nulls_first(ID), "UnaryExpression[NullType]")
    assert_type(nulls_last(ID), "UnaryExpression[NullType]")
    assert str(ID.desc().nulls_last()) == "id DESC NULLS LAST"


def test_custom_operator() -> None:
    assert_type(ID.op("&")(3), "ColumnElement[Integer]")
    assert_type(
        ID.op("=", is_comparison=True, return_type=Boolean())(3),
        "ColumnElement[Boolean]",
    )
    assert_type(ID.op("=", is_comparison=True)(3), "ColumnElement[Boolean]")
    assert_type(ID.bool_op("=")(3), "ColumnElement[Boolean]")
    # they can be put in a list with other conditions
    conditions = [ID > 1]
    conditions.append(ID.bool_op("=")(7))
    conditions.append(ID.op("=", is_comparison=True)(7))
    conditions.append(between(ID, 1, 7))
    assert value(and_(*conditions))
    assert value(ID.op("&")(3)) == 3
    assert value(ID.bool_op("=")(7))


if TYPE_CHECKING:
    ID.between(1)  # E
    ID.like()  # E
    conditions = [ID > 1]
    conditions.append(ID.op("&")(1))  # E
    conditions.append(1)  # E
    conditions.append(not_(ID))  # E
