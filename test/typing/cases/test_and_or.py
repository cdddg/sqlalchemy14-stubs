"""`sqlalchemy/sqlalchemy2-stubs#240`: and_() and or_() with True or False."""

from typing import Any
from typing import List
from typing import Optional
from typing import TYPE_CHECKING

from sqlalchemy import and_
from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import MetaData
from sqlalchemy import or_
from sqlalchemy import select
from sqlalchemy import sql
from sqlalchemy import Table
from sqlalchemy import true
from sqlalchemy.sql.elements import BooleanClauseList
from sqlalchemy.sql.elements import ColumnElement
from sqlalchemy.sql.sqltypes import Boolean
from typing_extensions import assert_type

table = Table("t", MetaData(), Column("a", Integer), Column("b", Integer))


def search(values: Optional[List[int]]) -> str:
    criteria = and_(
        table.c.a == 1,
        table.c.b.in_(values) if values is not None else True,
    )
    return str(select(table.c.a).where(criteria))


def test_conditional() -> None:
    assert "t.b IN" in search([1])
    assert "t.b IN" not in search(None)


def test_literal() -> None:
    assert str(and_(True, table.c.a == 1)) == "t.a = :a_1"
    assert str(or_(False, table.c.a == 1)) == "t.a = :a_1"
    assert_type(and_(True, table.c.a == 1), "BooleanClauseList[Any]")
    assert_type(or_(False, table.c.a == 1), "BooleanClauseList[Any]")
    assert str(and_(True)) == "true"
    assert str(or_(False)) == "false"


def test_list_of_criteria() -> None:
    criteria: "List[ColumnElement[Boolean]]" = [table.c.a == 1]
    assert str(and_(True, *criteria)) == "t.a = :a_1"
    assert str(or_(False, *criteria)) == "t.a = :a_1"
    assert str(sql.and_(True, *criteria)) == "t.a = :a_1"


def test_only_expressions() -> None:
    # the type is the same as without bool
    criteria = and_(table.c.a == 1, table.c.b == 2)
    assert_type(criteria, "BooleanClauseList[ColumnElement[Boolean]]")
    assert isinstance(criteria, BooleanClauseList)
    criteria = or_(table.c.a == 1, table.c.b == 2)
    assert_type(criteria, "BooleanClauseList[ColumnElement[Boolean]]")
    assert str(and_(table.c.a == 1, true())) == "t.a = :a_1"


def test_nested() -> None:
    criteria = or_(and_(True, table.c.a == 1), and_(table.c.b == 2, True))
    assert str(criteria) == "t.a = :a_1 OR t.b = :b_1"
    unused: "ColumnElement[Boolean]" = and_(True, table.c.a == 1)
    assert unused is not None


if TYPE_CHECKING:
    and_(table.c.a == 1, "a = 1")  # E
    or_(1, table.c.a == 1)  # E
    and_(True, [table.c.a == 1])  # E
    # valid SQL, but "AND NULL" is never what was meant
    and_(None, table.c.a == 1)  # E
    or_(True, object())  # E
