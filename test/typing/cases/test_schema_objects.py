"""Attributes and methods of the objects of a schema."""

from typing import Any
from typing import List
from typing import Literal
from typing import MutableMapping
from typing import Optional
from typing import Set
from typing import TYPE_CHECKING
from typing import Union

from sqlalchemy import CheckConstraint
from sqlalchemy import Column
from sqlalchemy import ColumnDefault
from sqlalchemy import Computed
from sqlalchemy import Constraint
from sqlalchemy import create_engine
from sqlalchemy import DDL
from sqlalchemy import DefaultClause
from sqlalchemy import event
from sqlalchemy import FetchedValue
from sqlalchemy import ForeignKey
from sqlalchemy import ForeignKeyConstraint
from sqlalchemy import func
from sqlalchemy import Identity
from sqlalchemy import Index
from sqlalchemy import inspect
from sqlalchemy import Integer
from sqlalchemy import MetaData
from sqlalchemy import PrimaryKeyConstraint
from sqlalchemy import Sequence
from sqlalchemy import String
from sqlalchemy import Table
from sqlalchemy import UniqueConstraint
from sqlalchemy.dialects.sqlite.base import SQLiteDialect
from sqlalchemy.pool import StaticPool
from sqlalchemy.schema import CreateIndex
from sqlalchemy.schema import CreateSchema
from sqlalchemy.schema import CreateSequence
from sqlalchemy.schema import CreateTable
from sqlalchemy.schema import DropSchema
from sqlalchemy.schema import DropTable
from sqlalchemy.schema import sort_tables
from sqlalchemy.sql import ClauseElement
from sqlalchemy.sql import ColumnElement
from sqlalchemy.sql.base import DedupeColumnCollection
from sqlalchemy.sql.compiler import SQLCompiler
from sqlalchemy.sql.functions import Function
from sqlalchemy.sql.functions import next_value
from sqlalchemy.util import FacadeDict
from typing_extensions import assert_type

metadata = MetaData(schema=None, info={"a": 1})
user = Table(
    "user",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("name", String(10), nullable=False, index=True),
    UniqueConstraint("name", name="uq"),
    CheckConstraint("id > 0", name="ck"),
    comment="a",
    info={"b": 2},
)
address = Table(
    "address",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("user_id", ForeignKey("user.id", ondelete="CASCADE")),
)


def test_metadata() -> None:
    assert_type(metadata.tables, "FacadeDict[str, Table]")
    assert_type(metadata.tables["user"], Table)
    assert_type(metadata.sorted_tables, "List[Table]")
    assert_type(metadata.is_bound(), bool)
    assert_type(metadata.info, "MutableMapping[Any, Any]")
    assert_type(metadata.schema, "Optional[str]")
    assert_type("user" in metadata, bool)
    assert "user" in metadata and "other" not in metadata
    assert metadata.sorted_tables == [user, address]
    engine = create_engine("sqlite://", poolclass=StaticPool)
    metadata.create_all(engine, tables=[user], checkfirst=False)
    other = MetaData()
    other.reflect(engine, only=["user"])
    assert list(other.tables) == ["user"]
    other.remove(other.tables["user"])
    other.clear()
    metadata.drop_all(engine)


def test_table() -> None:
    assert_type(user.name, str)
    assert_type(user.key, str)
    assert_type(user.fullname, str)
    assert_type(user.schema, "Optional[str]")
    assert_type(user.comment, "Optional[str]")
    assert_type(user.metadata, MetaData)
    assert_type(user.info, "MutableMapping[Any, Any]")
    assert_type(user.indexes, "Set[Index]")
    assert_type(user.constraints, "Set[Constraint]")
    assert_type(address.foreign_key_constraints, "Set[ForeignKeyConstraint]")
    assert_type(user.to_metadata(MetaData(), schema="a", name="b"), Table)
    copy = user.to_metadata(MetaData(), schema="a", name="b")
    assert copy.fullname == "a.b" and copy.c.keys() == ["id", "name"]
    user_id = Column("user_id", Integer)
    copy.append_column(user_id)
    copy.append_constraint(UniqueConstraint("user_id"))
    assert "user_id" in copy.c
    engine = create_engine("sqlite://", poolclass=StaticPool)
    user.create(engine, checkfirst=True)
    user.drop(engine)


def test_column() -> None:
    column = address.c.user_id
    assert_type(column.name, str)
    assert_type(column.key, "Optional[str]")
    assert_type(column.table, Any)
    assert_type(column.type, Any)
    assert_type(column.nullable, bool)
    assert_type(column.primary_key, bool)
    assert_type(column.unique, "Optional[bool]")
    assert_type(column.index, "Optional[bool]")
    assert_type(
        column.autoincrement, "Union[bool, Literal['auto', 'ignore_fk']]"
    )
    assert_type(column.default, "Optional[Any]")
    assert_type(column.onupdate, "Optional[Any]")
    assert column.server_default is None
    assert_type(column.server_onupdate, "Optional[FetchedValue]")
    assert_type(column.foreign_keys, "Set[ForeignKey]")
    assert_type(column.comment, "Optional[str]")
    assert_type(column.info, "MutableMapping[Any, Any]")
    assert_type(column.references(user.c.id), bool)
    assert_type(column.copy(), "Column[Any]")
    assert column.table is address
    assert column.references(user.c.id)
    assert not column.references(user.c.name)
    copy = column.copy()
    assert copy is not column and copy.name == "user_id"


def test_foreign_key() -> None:
    key = list(address.foreign_keys)[0]
    assert_type(key, ForeignKey)
    assert_type(key.column, "Column[Any]")
    assert_type(key.constraint, "Optional[ForeignKeyConstraint]")
    assert_type(key.target_fullname, str)
    assert_type(key.references(user), bool)
    assert_type(key.get_referent(user), "Column[Any]")
    assert_type(key.ondelete, "Optional[str]")
    assert_type(key.copy(schema="a"), ForeignKey)
    assert key.column is user.c.id and key.parent is address.c.user_id
    assert key.references(user) and key.get_referent(user) is user.c.id
    assert key.target_fullname == "user.id" and key.ondelete == "CASCADE"


def test_constraints() -> None:
    constraint = list(address.foreign_key_constraints)[0]
    assert_type(constraint, ForeignKeyConstraint)
    assert_type(constraint.referred_table, Table)
    assert_type(constraint.column_keys, "List[str]")
    assert_type(constraint.elements, "List[ForeignKey]")
    assert_type(constraint.columns, "DedupeColumnCollection[Column[Any]]")
    assert_type(constraint.table, Table)
    assert_type(constraint.copy(), ForeignKeyConstraint)
    assert constraint.referred_table is user
    assert constraint.column_keys == ["user_id"]
    key = user.primary_key
    assert_type(key, PrimaryKeyConstraint)
    assert_type(key.columns, "DedupeColumnCollection[Column[Any]]")
    assert_type(key.contains_column(user.c.id), bool)
    assert_type("id" in key, bool)
    assert_type(len(key), int)
    assert_type(list(key), "List[Column[Any]]")
    assert_type(key.copy(), PrimaryKeyConstraint)
    assert key.contains_column(user.c.id) and "id" in key and len(key) == 1
    unique = UniqueConstraint("id", "name", name="a", deferrable=True)
    assert_type(unique, UniqueConstraint)
    assert_type(unique.name, "Optional[str]")
    assert_type(unique.deferrable, "Optional[bool]")
    assert_type(unique.copy(), UniqueConstraint)
    check = CheckConstraint("id > 0", name="a")
    assert_type(check, CheckConstraint)
    assert_type(check.sqltext, ClauseElement)
    assert_type(check.copy(), CheckConstraint)
    assert str(check.sqltext) == "id > 0"


def test_index() -> None:
    index = Index("ix", user.c.name, func.lower(user.c.name), unique=True)
    assert_type(index, Index)
    assert_type(index.name, str)
    assert_type(index.unique, bool)
    assert_type(index.columns, "DedupeColumnCollection[Column[Any]]")
    assert_type(index.expressions, "List[ColumnElement[Any]]")
    assert_type(index.table, "Optional[Table]")
    assert index.table is user and len(index.expressions) == 2
    assert isinstance(index.expressions[1], Function)
    user.indexes.remove(index)
    engine = create_engine("sqlite://", poolclass=StaticPool)
    user.create(engine)
    assert_type(Index("other", user.c.name).create(engine), Index)
    names = [index["name"] for index in inspect(engine).get_indexes("user")]
    assert "other" in names


def test_defaults() -> None:
    scalar, call = ColumnDefault(1), ColumnDefault(lambda: 1)
    assert_type(scalar, ColumnDefault)
    assert_type(scalar.arg, Any)
    assert_type(scalar.is_scalar, bool)
    assert_type(scalar.is_callable, bool)
    assert_type(scalar.is_clause_element, bool)
    assert scalar.is_scalar and call.is_callable
    assert ColumnDefault(func.now()).is_clause_element
    sequence = Sequence("a", start=1, increment=2, schema="b")
    assert_type(sequence, "Sequence[Integer]")
    assert_type(sequence.name, str)
    assert_type(sequence.start, "Optional[int]")
    assert_type(sequence.next_value(), "next_value[Integer]")
    assert (sequence.start, sequence.increment) == (1, 2)
    assert_type(DefaultClause("a").arg, Any)
    computed = Computed("id + 1", persisted=True)
    assert_type(computed, Computed)
    assert_type(computed.sqltext, ClauseElement)
    assert_type(computed.persisted, "Optional[bool]")
    assert_type(computed.copy(), Computed)
    assert Column("a", Integer, computed).computed is computed
    assert computed.column is not None and computed.column.name == "a"
    identity = Identity(always=True, start=1)
    assert_type(identity, Identity)
    assert_type(identity.always, bool)
    assert_type(identity.copy(), Identity)
    assert Column("a", Integer, identity).identity is identity


def test_ddl() -> None:
    create = CreateTable(user, if_not_exists=True)
    assert_type(create, CreateTable)
    assert_type(create.compile(), SQLCompiler)
    assert_type(str(create.compile(dialect=SQLiteDialect())), str)
    assert_type(create.execute_if(dialect="sqlite"), CreateTable)
    assert_type(DDL("SELECT 1"), DDL)
    assert_type(DDL("SELECT 1").execute_if(dialect="sqlite"), DDL)
    assert_type(sort_tables([address, user]), "List[Table]")
    assert "CREATE TABLE IF NOT EXISTS" in str(create)
    assert sort_tables([address, user]) == [user, address]
    listener = DDL("CREATE INDEX a ON address (id)")
    event.listen(address, "after_create", listener.execute_if(dialect="a"))
    statements = [DropTable(user), CreateIndex(Index("a", user.c.id))]
    assert "DROP TABLE" in str(statements[0])
    assert "CREATE INDEX a" in str(statements[1])
    assert "CREATE SCHEMA a" in str(CreateSchema("a"))
    assert "DROP SCHEMA a CASCADE" in str(DropSchema("a", cascade=True))
    assert "CREATE SEQUENCE a" in str(CreateSequence(Sequence("a")))


if TYPE_CHECKING:
    user.to_metadata(MetaData()).id  # E
    metadata.sorted_tables.name  # E
    Sequence("a").start.id  # E
