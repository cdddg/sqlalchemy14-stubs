"""Every method of select() and of the sets of selects."""

from typing import Any
from typing import Dict
from typing import List
from typing import Optional
from typing import TYPE_CHECKING

from sqlalchemy import Boolean
from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import except_
from sqlalchemy import except_all
from sqlalchemy import exists
from sqlalchemy import ForeignKey
from sqlalchemy import func
from sqlalchemy import Integer
from sqlalchemy import intersect
from sqlalchemy import intersect_all
from sqlalchemy import LABEL_STYLE_TABLENAME_PLUS_COL
from sqlalchemy import MetaData
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy import Table
from sqlalchemy import union
from sqlalchemy import union_all
from sqlalchemy.dialects.sqlite.base import SQLiteDialect
from sqlalchemy.engine import Connection
from sqlalchemy.sql import Alias
from sqlalchemy.sql import ColumnElement
from sqlalchemy.sql import CompoundSelect
from sqlalchemy.sql import Join
from sqlalchemy.sql import Select
from sqlalchemy.sql import Subquery
from sqlalchemy.sql.base import ImmutableColumnCollection
from sqlalchemy.sql.compiler import SQLCompiler
from sqlalchemy.sql.elements import BooleanClauseList
from sqlalchemy.sql.elements import Label
from sqlalchemy.sql.selectable import CTE
from sqlalchemy.sql.selectable import Exists
from sqlalchemy.sql.selectable import Lateral
from sqlalchemy.sql.selectable import ScalarSelect
from typing_extensions import assert_type

metadata = MetaData()
user = Table(
    "user",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("name", String(10)),
)
address = Table(
    "address",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("user_id", ForeignKey("user.id")),
)
STMT: "Select[Any]" = select(user.c.id, user.c.name)


def new_connection() -> Connection:
    connection = create_engine("sqlite://").connect()
    metadata.create_all(connection)
    connection.execute(user.insert(), [{"name": "a"}, {"name": "b"}])
    connection.execute(address.insert(), {"user_id": 1})
    return connection


def test_criteria() -> None:
    connection = new_connection()
    assert_type(STMT.where(user.c.id == 1, user.c.name == "a"), "Select[Any]")
    assert_type(STMT.filter(user.c.id == 1), "Select[Any]")
    assert_type(STMT.filter_by(id=1), "Select[Any]")
    assert_type(STMT.group_by(user.c.id).having(user.c.id > 1), "Select[Any]")
    assert_type(STMT.order_by(user.c.id.desc(), user.c.name), "Select[Any]")
    assert_type(STMT.distinct(), "Select[Any]")
    assert_type(STMT.limit(1), "Select[Any]")
    assert_type(STMT.offset(1), "Select[Any]")
    assert_type(STMT.slice(0, 1), "Select[Any]")
    assert_type(STMT.fetch(1, with_ties=True), "Select[Any]")
    assert_type(STMT.with_for_update(nowait=True, of=user), "Select[Any]")
    assert_type(STMT.params(a=1), "Select[Any]")
    assert connection.execute(STMT.filter_by(id=1)).one() == (1, "a")
    assert connection.execute(STMT.where(user.c.id == 2)).one() == (2, "b")
    assert len(connection.execute(STMT.limit(1)).all()) == 1
    assert len(connection.execute(STMT.offset(1)).all()) == 1


def test_from() -> None:
    connection = new_connection()
    assert_type(STMT.select_from(user), "Select[Any]")
    assert_type(STMT.join(address), "Select[Any]")
    assert_type(
        STMT.join(address, address.c.user_id == user.c.id, isouter=True),
        "Select[Any]",
    )
    assert_type(STMT.outerjoin(address), "Select[Any]")
    assert_type(STMT.join_from(user, address), "Select[Any]")
    assert_type(STMT.outerjoin_from(user, address), "Select[Any]")
    assert_type(STMT.correlate(user), "Select[Any]")
    assert_type(STMT.correlate_except(user), "Select[Any]")
    assert_type(STMT.prefix_with("DISTINCT"), "Select[Any]")
    assert_type(STMT.suffix_with("a"), "Select[Any]")
    assert_type(STMT.with_hint(user, "a"), "Select[Any]")
    assert_type(STMT.with_statement_hint("a"), "Select[Any]")
    joined = select(user.c.id).select_from(user)
    assert len(connection.execute(joined.join(address)).all()) == 1
    assert len(connection.execute(joined.outerjoin(address)).all()) == 2


def test_columns() -> None:
    assert_type(STMT.add_columns(user.c.id), "Select[Any]")
    assert_type(STMT.with_only_columns(user.c.id), "Select[Any]")
    assert_type(STMT.reduce_columns(), "Select[Any]")
    assert_type(
        STMT.selected_columns, "ImmutableColumnCollection[ColumnElement[Any]]"
    )
    assert_type(
        STMT.exported_columns, "ImmutableColumnCollection[ColumnElement[Any]]"
    )
    assert_type(STMT.column_descriptions, "List[Dict[str, Any]]")
    assert len(STMT.with_only_columns(user.c.id).selected_columns) == 1
    assert len(STMT.add_columns(user.c.id).selected_columns) == 3
    assert "name" in STMT.selected_columns


def test_options() -> None:
    assert_type(STMT.options(), "Select[Any]")
    assert_type(STMT.execution_options(a=1), "Select[Any]")
    assert_type(
        STMT.set_label_style(LABEL_STYLE_TABLENAME_PLUS_COL), "Select[Any]"
    )
    assert_type(STMT.compile(), SQLCompiler)
    assert_type(str(STMT.compile(dialect=SQLiteDialect())), str)
    assert_type(STMT.is_derived_from(user), bool)
    assert STMT.is_derived_from(user)
    assert STMT.execution_options(a=1).get_execution_options() == {"a": 1}


def test_whereclause() -> None:
    assert_type(STMT.whereclause, "Optional[ColumnElement[Any]]")
    assert STMT.whereclause is None
    where = STMT.where(user.c.id == 1).whereclause
    assert where is not None
    assert str(where.compile()) == '"user".id = :id_1'
    both = STMT.where(user.c.id == 1, user.c.id == 2).whereclause
    assert isinstance(both, BooleanClauseList)


def test_sets() -> None:
    connection = new_connection()
    first, second = STMT.where(user.c.id == 1), STMT.where(user.c.id == 2)
    assert_type(first.union(second), CompoundSelect)
    assert_type(first.union_all(second), CompoundSelect)
    assert_type(first.intersect(second), CompoundSelect)
    assert_type(first.intersect_all(second), CompoundSelect)
    assert_type(first.except_(second), CompoundSelect)
    assert_type(first.except_all(second), CompoundSelect)
    assert_type(union(first, second), CompoundSelect)
    assert_type(union_all(first, second), CompoundSelect)
    assert_type(intersect(first, second), CompoundSelect)
    assert_type(intersect_all(first, second), CompoundSelect)
    assert_type(except_(first, second), CompoundSelect)
    assert_type(except_all(first, second), CompoundSelect)
    stmt = first.union_all(second)
    assert_type(stmt.order_by("id"), CompoundSelect)
    assert_type(stmt.limit(1), CompoundSelect)
    assert_type(stmt.offset(1), CompoundSelect)
    assert_type(stmt.group_by("id"), CompoundSelect)
    assert_type(stmt.subquery(), Subquery)
    assert_type(stmt.alias(), Subquery)
    assert_type(stmt.cte(), CTE)
    assert_type(
        stmt.selected_columns, "ImmutableColumnCollection[ColumnElement[Any]]"
    )
    assert len(connection.execute(stmt).all()) == 2
    assert connection.execute(stmt.order_by("id").limit(1)).one() == (1, "a")
    assert connection.execute(first.except_(second)).one() == (1, "a")


def test_subqueries() -> None:
    connection = new_connection()
    subquery = STMT.subquery("a")
    assert_type(subquery, Subquery)
    assert_type(subquery.c, "ImmutableColumnCollection[ColumnElement[Any]]")
    assert_type(subquery.c.id, "ColumnElement[Any]")
    assert_type(
        subquery.columns, "ImmutableColumnCollection[ColumnElement[Any]]"
    )
    assert_type(subquery.select(), "Select[Any]")
    assert_type(subquery.alias(), Alias)
    assert_type(
        subquery.join(address, address.c.user_id == subquery.c.id), Join
    )
    assert_type(STMT.alias("a"), Subquery)
    assert_type(STMT.select(), "Select[Any]")
    assert_type(STMT.lateral("a"), Lateral)
    assert_type(STMT.cte("a", recursive=True), CTE)
    assert_type(STMT.cte("a").union(STMT), CTE)
    assert_type(STMT.cte("a").union_all(STMT), CTE)
    assert_type(STMT.cte("a").alias("b"), CTE)
    assert_type(STMT.exists(), Exists)
    assert_type(STMT.label("a"), "Label[Any]")
    assert_type(STMT.scalar_subquery(), ScalarSelect)
    assert_type(STMT.as_scalar(), ScalarSelect)
    assert isinstance(STMT.alias("a"), Subquery)
    assert isinstance(STMT.lateral("a"), Lateral)
    assert isinstance(STMT.cte("a").union(STMT), CTE)
    assert isinstance(select(user.c.id).label("a"), Label)
    assert connection.execute(select(subquery.c.name)).scalars().first() == "a"


def test_scalar_subquery() -> None:
    connection = new_connection()
    subquery = select(func.max(user.c.id)).scalar_subquery()
    assert_type(subquery, ScalarSelect)
    assert_type(subquery.where(user.c.id == 1), ScalarSelect)
    assert_type(subquery + 1, "ColumnElement[Any]")
    assert_type(subquery.label("a"), "Label[Any]")
    assert connection.scalar(select(subquery + 1)) == 3
    assert connection.scalar(select(subquery.where(user.c.id == 1))) == 1


def test_exists() -> None:
    connection = new_connection()
    where = exists().where(address.c.user_id == user.c.id)
    assert_type(exists(), Exists)
    assert_type(exists(STMT), Exists)
    assert_type(where, Exists)
    assert_type(where.select_from(address), Exists)
    assert_type(where.correlate(user), Exists)
    assert_type(where.correlate_except(address), Exists)
    assert_type(where.select(), "Select[Any]")
    assert_type(exists().where(user.c.id == 1, user.c.name == "a"), Exists)
    assert_type(~where, "ColumnElement[Boolean]")
    assert connection.execute(STMT.where(where)).one() == (1, "a")
    assert connection.execute(STMT.where(~where)).one() == (2, "b")
    both = exists().where(
        address.c.user_id == user.c.id, address.c.user_id == 2
    )
    assert connection.execute(STMT.where(both)).all() == []


if TYPE_CHECKING:
    STMT.whereclause.compile()  # E
    STMT.where(user.c.id == 1).none  # E
    STMT.subquery().where(user.c.id == 1)  # E
    alias: Alias = STMT.subquery()  # E
