"""The attributes of tables, constraints and FROM clauses."""

from typing import Any
from typing import Collection
from typing import Dict
from typing import Iterator
from typing import List
from typing import Optional
from typing import Set
from typing import TYPE_CHECKING
from typing import Union

from sqlalchemy import Boolean
from sqlalchemy import Column
from sqlalchemy import column
from sqlalchemy import DDL
from sqlalchemy import DefaultClause
from sqlalchemy import ForeignKey
from sqlalchemy import Integer
from sqlalchemy import MetaData
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy import Table
from sqlalchemy import table
from sqlalchemy import UniqueConstraint
from sqlalchemy import values
from sqlalchemy.dialects import mysql
from sqlalchemy.schema import CreateColumn
from sqlalchemy.schema import CreateTable
from sqlalchemy.schema import DropConstraint
from sqlalchemy.schema import DropSchema
from sqlalchemy.sql import Alias
from sqlalchemy.sql import ColumnElement
from sqlalchemy.sql import FromClause
from sqlalchemy.sql.dml import ValuesBase
from sqlalchemy.util import immutabledict
from typing_extensions import assert_type

METADATA = MetaData()
USER = Table(
    "user",
    METADATA,
    Column("id", Integer, primary_key=True),
    Column("name", String(10)),
)
TAG = Table(
    "tag",
    METADATA,
    Column("id", Integer, primary_key=True),
    Column("user_id", ForeignKey("other.user.id"), nullable=False),
    Column("name", String(10), server_default="a"),
    schema="other",
)
OTHER_USER = USER.to_metadata(METADATA, schema="other")


def test_table() -> None:
    assert_type(USER.name, str)
    assert_type(USER.fullname, str)
    assert_type(USER.schema, "Optional[str]")
    assert USER.name == "user" and USER.schema is None
    assert TAG.name.upper() == "TAG" and TAG.fullname == "other.tag"
    assert TAG.schema is not None and TAG.schema.upper() == "OTHER"
    assert [item.name for item in METADATA.sorted_tables].count("user") == 2


def test_table_clause() -> None:
    clause = table("a", column("id", Integer), schema="b")
    assert_type(clause.name, str)
    assert_type(clause.fullname, str)
    assert_type(clause.schema, "Optional[str]")
    assert_type(clause.foreign_keys, "Set[ForeignKey]")
    assert clause.name == "a" and clause.fullname == "b.a"


def test_from_clause() -> None:
    def schema(clause: FromClause) -> Optional[str]:
        assert_type(clause.schema, "Optional[str]")
        return clause.schema

    assert schema(USER) is None and schema(TAG) == "other"
    assert schema(select(USER.c.id).subquery()) is None


def test_foreign_key() -> None:
    (key,) = TAG.foreign_keys
    # mypy also calls Column.__get__() for a property
    assert_type(key.parent, "Union[Column[Any], Any]")  # E[mypy,mypy-plugin]
    assert_type(TAG.c.user_id.foreign_keys, "Set[ForeignKey]")
    assert list(TAG.c.user_id.foreign_keys) == [key]
    # no check for None is needed, but it is possible
    assert key.parent.name == "user_id"
    assert key.parent is not None
    assert key.column.table is OTHER_USER
    default = TAG.c.name.server_default
    assert isinstance(default, DefaultClause)
    assert_type(default.column, "Optional[Column[Any]]")  # E[mypy,mypy-plugin]
    assert default.column is TAG.c.name


def test_foreign_keys_of_expression() -> None:
    def check(expression: "ColumnElement[Integer]") -> int:
        assert_type(expression.foreign_keys, "Collection[ForeignKey]")
        assert_type(expression.anon_label, str)
        return len(expression.foreign_keys)

    assert check(TAG.c.user_id) == 1 and check(TAG.c.id + 1) == 0


def test_join() -> None:
    join = OTHER_USER.join(TAG)
    assert_type(join.onclause, "ColumnElement[Boolean]")
    assert_type(join.isouter, bool)
    assert join.left.name == "user" and join.right.name == "tag"
    assert "other.tag.user_id" in str(join.onclause)


def test_alias() -> None:
    assert USER.alias("a").element.name == "user"
    assert select(USER.c.id).subquery().element.froms == [USER]
    assert select(USER.c.id).cte().element.froms == [USER]


def test_values() -> None:
    data = values(column("a", Integer), name="v").data([(1,)])
    assert_type(data.name, "Optional[str]")
    assert_type(data.literal_binds, bool)
    assert data.name == "v"


def test_select() -> None:
    stmt = select(USER.c.id, TAG.c.id).where(USER.c.id == 1)
    assert_type(stmt.froms, "List[Any]")
    assert_type(stmt.get_final_froms(), "List[Any]")
    assert_type(stmt.inner_columns, "Iterator[Any]")
    assert_type(stmt.column_descriptions, "List[Dict[str, Any]]")
    assert_type(stmt.get_execution_options(), "immutabledict[str, Any]")
    # the items are Any, an item is a Table most of the time
    assert [clause.name for clause in stmt.froms] == ["user", "tag"]
    first: Table = stmt.get_final_froms()[0]
    assert first is USER
    assert [item.name for item in stmt.inner_columns] == ["id", "id"]
    assert stmt.column_descriptions[0]["name"] == "id"
    stmt = stmt.execution_options(a=1)
    assert stmt.get_execution_options()["a"] == 1


def test_compound_select() -> None:
    stmt = select(USER.c.id).union(select(TAG.c.id))
    assert_type(stmt.selects, "List[Any]")
    assert [item.froms for item in stmt.selects] == [[USER], [TAG]]


def test_insert_from_select() -> None:
    insert = TAG.insert().from_select(["id"], select(USER.c.id))
    assert_type(insert.select, "Optional[Any]")
    assert insert.select is not None and insert.select.froms == [USER]
    assert TAG.insert().select is None

    def selected(statement: ValuesBase) -> None:
        assert_type(statement.select, "Optional[Any]")

    selected(insert)


def test_mysql_insert() -> None:
    insert = mysql.insert(USER)
    assert_type(insert.inserted_alias, Alias)
    insert = insert.on_duplicate_key_update(name=insert.inserted_alias.c.name)
    assert "name = VALUES(name)" in str(
        insert.compile(dialect=mysql.dialect())
    )


def test_ddl() -> None:
    columns = CreateTable(USER).columns
    assert_type(columns, "List[CreateColumn]")
    assert_type(columns[0].element, Any)
    assert [item.element.name for item in columns] == ["id", "name"]
    assert_type(DDL("SELECT 1", context={"a": 1}).context, "Dict[str, Any]")
    assert_type(
        DropConstraint(UniqueConstraint("a"), cascade=True).cascade, bool
    )
    assert_type(DropSchema("a").cascade, bool)
    assert DropConstraint(UniqueConstraint("a"), cascade=True).cascade


if TYPE_CHECKING:
    number: int = USER.name  # E
    USER.name.uper()  # E
    # can be None
    USER.schema.upper()  # E
    TAG.insert().select.froms  # E
    select(USER.c.id).froms.foo  # E
    select(USER.c.id).column_descriptions["name"]  # E
    text: str = CreateTable(USER).columns  # E
