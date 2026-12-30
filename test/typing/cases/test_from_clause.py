"""Tables, aliases, joins and VALUES."""

from typing import Any
from typing import Optional
from typing import Set
from typing import TYPE_CHECKING
from typing import Union

from sqlalchemy import bindparam
from sqlalchemy import Boolean
from sqlalchemy import Column
from sqlalchemy import column
from sqlalchemy import create_engine
from sqlalchemy import ForeignKey
from sqlalchemy import func
from sqlalchemy import Integer
from sqlalchemy import MetaData
from sqlalchemy import PrimaryKeyConstraint
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy import subquery
from sqlalchemy import Table
from sqlalchemy import table
from sqlalchemy import text
from sqlalchemy import values
from sqlalchemy.sql import Alias
from sqlalchemy.sql import ClauseElement
from sqlalchemy.sql import ColumnElement
from sqlalchemy.sql import Delete
from sqlalchemy.sql import Insert
from sqlalchemy.sql import Join
from sqlalchemy.sql import Select
from sqlalchemy.sql import Subquery
from sqlalchemy.sql import TableClause
from sqlalchemy.sql import TableSample
from sqlalchemy.sql import Update
from sqlalchemy.sql import Values
from sqlalchemy.sql.base import ImmutableColumnCollection
from sqlalchemy.sql.elements import TextClause
from sqlalchemy.sql.selectable import CTE
from sqlalchemy.sql.selectable import Lateral
from sqlalchemy.sql.selectable import ScalarSelect
from sqlalchemy.sql.selectable import TextualSelect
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


def test_table() -> None:
    assert_type(user.c, "ImmutableColumnCollection[Column[Any]]")
    assert_type(user.columns, "ImmutableColumnCollection[Column[Any]]")
    assert_type(user.c.id, "Column[Any]")
    assert_type(user.c["id"], "Column[Any]")
    assert_type(
        user.exported_columns, "ImmutableColumnCollection[ColumnElement[Any]]"
    )
    assert_type(user.primary_key, PrimaryKeyConstraint)
    assert_type(user.foreign_keys, "Set[ForeignKey]")
    assert_type(user.select(), "Select[Any]")
    assert_type(user.insert(), Insert)
    assert_type(user.update(), Update)
    assert_type(user.delete(), Delete)
    assert_type(user.alias("a"), Alias)
    assert_type(user.join(address), Join)
    assert_type(user.outerjoin(address), Join)
    assert_type(user.lateral(), Lateral)
    assert_type(
        user.tablesample(func.bernoulli(1), name="a", seed=func.random()),
        TableSample,
    )
    assert_type(user.is_derived_from(user), bool)
    assert_type(
        user.corresponding_column(user.c.id), "Optional[ColumnElement[Any]]"
    )
    assert_type(user.description, str)
    assert user.corresponding_column(address.c.id) is None
    assert user.is_derived_from(user) and not user.is_derived_from(address)
    assert user.c.keys() == ["id", "name"]
    assert [column.name for column in user.c] == ["id", "name"]
    assert user.c.id in user.c.values()
    assert user.c.get("other") is None


def test_alias() -> None:
    alias = user.alias("a")
    assert_type(alias.c, "ImmutableColumnCollection[ColumnElement[Any]]")
    assert_type(alias.c.id, "ColumnElement[Any]")
    assert_type(alias.name, str)
    assert_type(alias.select(), "Select[Any]")
    assert_type(alias.alias("b"), Alias)
    assert_type(alias.join(address, address.c.user_id == alias.c.id), Join)
    assert_type(alias.original, ClauseElement)
    assert_type(alias.is_derived_from(user), bool)
    assert alias.original is user
    assert alias.name == "a"


def test_subquery() -> None:
    subquery_ = subquery("a", [user.c.id])
    assert_type(subquery_, Subquery)
    assert isinstance(subquery_, Subquery)


def test_join() -> None:
    join = user.join(address)
    assert_type(join, Join)
    assert_type(join.left, Any)
    assert_type(join.right, Any)
    assert_type(join.onclause, "ColumnElement[Boolean]")
    assert_type(join.isouter, bool)
    assert_type(join.select(), "Select[Any]")
    assert_type(join.alias(), "Union[Subquery, Join]")
    assert_type(join.alias(flat=True), "Union[Subquery, Join]")
    assert_type(join.outerjoin(user.alias(), user.c.id == 1), Join)
    assert_type(join.is_derived_from(user), bool)
    assert isinstance(join.alias(), Subquery)
    assert isinstance(join.alias(flat=True), Join)
    assert join.is_derived_from(user) and not join.isouter
    assert len(join.c) == 4


def test_lightweight_table() -> None:
    table_ = table("user", column("id", Integer), column("name"))
    assert_type(table_, TableClause)
    assert_type(table_.c, "ImmutableColumnCollection[ColumnElement[Any]]")
    assert_type(table_.c.id, "ColumnElement[Any]")
    assert_type(table_.insert(), Insert)
    assert_type(table_.update(), Update)
    assert_type(table_.delete(), Delete)
    assert_type(table_.select(), "Select[Any]")
    assert_type(table_.alias(), Alias)
    assert table_.c.keys() == ["id", "name"]


def test_values() -> None:
    clause = values(column("id", Integer), column("name", String), name="v")
    assert_type(clause, Values)
    assert_type(clause.data([(1, "a"), (2, "b")]), Values)
    assert_type(clause.data([(1, "a")]).alias("a"), Values)
    assert_type(clause.data([(1, "a")]).lateral("a"), Values)
    assert_type(clause.c.id, "ColumnElement[Any]")
    sql = str(select(clause.data([(1, "a")]).c.id))
    assert sql.startswith("SELECT v.id")


def test_text() -> None:
    clause = text("SELECT id, name FROM user WHERE id = :id")
    assert_type(clause, TextClause)
    assert_type(clause.bindparams(id=1), TextClause)
    assert_type(clause.bindparams(bindparam("id", type_=Integer)), TextClause)
    assert_type(clause.columns(user.c.id, user.c.name), TextualSelect)
    assert_type(clause.columns(id=Integer, name=String), TextualSelect)
    assert_type(clause.columns(user.c.id).subquery("a"), Subquery)
    assert_type(clause.columns(user.c.id).cte("a"), CTE)
    assert_type(clause.columns(user.c.id).scalar_subquery(), ScalarSelect)
    with create_engine("sqlite://").connect() as connection:
        metadata.create_all(connection)
        connection.execute(user.insert(), {"name": "a"})
        stmt = clause.bindparams(id=1).columns(user.c.id, user.c.name)
        assert connection.execute(stmt).one() == (1, "a")
        subquery = stmt.subquery("a")
        assert connection.scalar(select(subquery.c.name)) == "a"


if TYPE_CHECKING:
    user.join(address).where(user.c.id == 1)  # E
    user.alias(1)  # E
    user.corresponding_column(user.c.id).name  # E
    join: Join = user.alias()  # E
