"""`sqlalchemy/sqlalchemy2-stubs#229`: arguments of Table."""

from typing import Any
from typing import Dict
from typing import List
from typing import TYPE_CHECKING

import pytest
from sqlalchemy import CheckConstraint
from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import ForeignKeyConstraint
from sqlalchemy import Index
from sqlalchemy import inspect
from sqlalchemy import Integer
from sqlalchemy import MetaData
from sqlalchemy import String
from sqlalchemy import Table
from sqlalchemy import UniqueConstraint
from sqlalchemy.exc import ArgumentError
from sqlalchemy.schema import BLANK_SCHEMA
from sqlalchemy.schema import SchemaItem
from sqlalchemy.sql.elements import quoted_name
from typing_extensions import assert_type


def test_items() -> None:
    metadata = MetaData()
    table = Table(
        "user",
        metadata,
        Column("id", Integer, primary_key=True),
        Column("name", String(30)),
        Column("parent_id", Integer),
        UniqueConstraint("name"),
        CheckConstraint("id > 0"),
        ForeignKeyConstraint(["parent_id"], ["user.id"]),
        Index("ix_name", "name"),
    )
    assert_type(table, Table)
    assert len(table.c) == 3
    items: List[SchemaItem] = [Column("a", Integer), Column("b", Integer)]
    assert len(Table("a", metadata, *items).c) == 2


def test_shared_items() -> None:
    def table(name: str, with_id: bool) -> Table:
        return Table(
            name,
            metadata,
            Column("id", Integer) if with_id else None,
            *shared,
        )

    metadata = MetaData()
    # mypy uses List[object] for columns of different types
    shared = [Column("a", Integer), Column("b", String(50))]
    assert len(table("a", with_id=False).c) == 2
    shared = [Column("a", Integer), Column("b", String(50))]
    assert len(table("b", with_id=True).c) == 3
    # that is why this is not an error for a type checker
    with pytest.raises(ArgumentError):
        Table("c", metadata, "id")


def test_options() -> None:
    def listener(table: Table, metadata: MetaData) -> None:
        names.append(table.name)

    names: List[str] = []
    table = Table(
        quoted_name("a", True),
        MetaData(schema="b"),
        Column("id", Integer),
        comment="c",
        implicit_returning=False,
        info={"d": 1},
        listeners=[("after_parent_attach", listener)],
        prefixes=["TEMPORARY"],
        quote=True,
        quote_schema=None,
        schema="e",
    )
    assert names == ["a"]
    assert table.fullname == "e.a"
    assert table.comment == "c"
    assert Table("a", MetaData(schema="b"), schema=BLANK_SCHEMA).schema is None


def test_dialect_options() -> None:
    options: Dict[str, Any] = {"mysql_charset": "utf8mb4"}
    table = Table("a", MetaData(), mysql_engine="InnoDB", **options)
    assert table.dialect_options["mysql"]["engine"] == "InnoDB"


def test_existing() -> None:
    metadata = MetaData()
    table = Table("a", metadata, Column("id", Integer))
    assert Table("a", metadata, mustexist=True) is table
    assert Table("a", metadata, keep_existing=True) is table
    new = Table("a", metadata, Column("b", Integer), extend_existing=True)
    assert len(new.c) == 2


def test_autoload() -> None:
    engine = create_engine("sqlite://")
    with engine.connect() as connection:
        connection.exec_driver_sql("create table a (id integer, b integer)")
        table = Table(
            "a",
            MetaData(),
            autoload_with=connection,
            include_columns=["id"],
            resolve_fks=False,
        )
        assert table.c.keys() == ["id"]
        inspector = inspect(connection)
        table = Table("a", MetaData(), autoload_with=inspector)
        assert table.c.keys() == ["id", "b"]


if TYPE_CHECKING:
    Table()  # E
    Table("a")  # E
    Table(5, 6)  # E
    Table("a", Column("id", Integer))  # E
    Table("a", MetaData(), extend_existing="yes")  # E
    Table("a", MetaData(), schema=1)  # E
    Table("a", MetaData(), prefixes=1)  # E
    Table(name="a", metadata=MetaData())  # E
