"""The methods of an Inspector."""

from typing import Any
from typing import Dict
from typing import List
from typing import Optional
from typing import Tuple
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint
from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import ForeignKey
from sqlalchemy import inspect
from sqlalchemy import Integer
from sqlalchemy import MetaData
from sqlalchemy import String
from sqlalchemy import Table
from sqlalchemy import UniqueConstraint
from sqlalchemy.engine import Engine
from sqlalchemy.engine import Inspector
from sqlalchemy.pool import StaticPool
from typing_extensions import assert_type

metadata = MetaData()
parent = Table(
    "parent",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("name", String(10), index=True),
    UniqueConstraint("name", name="uq_name"),
    CheckConstraint("id > 0", name="ck_id"),
)
child = Table("child", metadata, Column("parent_id", ForeignKey("parent.id")))


def new_engine() -> Engine:
    engine = create_engine("sqlite://", poolclass=StaticPool)
    metadata.create_all(engine)
    return engine


def test_names() -> None:
    inspector = inspect(new_engine())
    assert_type(inspector, Inspector)
    assert_type(Inspector.from_engine(new_engine()), Inspector)
    assert_type(inspector.default_schema_name, str)
    assert_type(inspector.get_schema_names(), "List[str]")
    assert_type(inspector.get_table_names(), "List[str]")
    assert_type(inspector.get_view_names(), "List[str]")
    assert_type(inspector.get_temp_table_names(), "List[str]")
    assert_type(inspector.get_temp_view_names(), "List[str]")
    assert_type(inspector.has_table("parent"), bool)
    assert_type(
        inspector.get_sorted_table_and_fkc_names(),
        "List[Tuple[Optional[str], List[Tuple[str, str]]]]",
    )
    assert inspector.default_schema_name == "main"
    assert inspector.get_table_names(schema="main") == ["child", "parent"]
    assert inspector.has_table("parent") and not inspector.has_table("other")


def test_table() -> None:
    inspector = inspect(new_engine())
    assert_type(inspector.get_columns("parent"), "List[Dict[str, Any]]")
    assert_type(inspector.get_pk_constraint("parent"), "Dict[str, Any]")
    assert_type(inspector.get_foreign_keys("child"), "List[Dict[str, Any]]")
    assert_type(inspector.get_indexes("parent"), "List[Dict[str, Any]]")
    assert_type(
        inspector.get_unique_constraints("parent"), "List[Dict[str, Any]]"
    )
    assert_type(
        inspector.get_check_constraints("parent"), "List[Dict[str, Any]]"
    )
    columns = inspector.get_columns("parent")
    assert {column["name"] for column in columns} == {"id", "name"}
    key = inspector.get_foreign_keys("child")[0]
    assert key["referred_table"] == "parent"
    assert inspector.get_pk_constraint("parent")["constrained_columns"] == [
        "id"
    ]
    assert inspector.get_check_constraints("parent")[0]["name"] == "ck_id"
    assert inspector.get_unique_constraints("parent")[0]["name"] == "uq_name"
    assert len(inspector.get_indexes("parent")) == 1


def test_reflect() -> None:
    engine = new_engine()
    table = Table("parent", MetaData())
    inspect(engine).reflect_table(table, None)
    assert table.c.id.primary_key and "name" in table.c


if TYPE_CHECKING:
    inspect(new_engine()).get_columns()  # E
    inspect(new_engine()).get_columns(1)  # E
    inspect(new_engine()).has_table("a").upper()  # E
