"""Sequence of a database."""

from typing import TYPE_CHECKING

from sqlalchemy import BigInteger
from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import MetaData
from sqlalchemy import select
from sqlalchemy import Sequence
from sqlalchemy import Table
from sqlalchemy.dialects.postgresql import psycopg2
from sqlalchemy.schema import CreateSequence
from sqlalchemy.schema import CreateTable
from typing_extensions import assert_type


def test_without_data_type() -> None:
    sequence = Sequence("item_id")
    assert_type(sequence, "Sequence[Integer]")
    assert sequence.name == "item_id"
    assert sequence.data_type is None
    ddl = str(CreateSequence(sequence))
    assert ddl.startswith("CREATE SEQUENCE item_id")


def test_options() -> None:
    sequence = Sequence(
        "item_id", start=10, increment=2, schema="app", metadata=MetaData()
    )
    assert_type(sequence, "Sequence[Integer]")
    ddl = str(CreateSequence(sequence))
    assert "app.item_id" in ddl
    assert "START WITH 10" in ddl
    assert "INCREMENT BY 2" in ddl
    assert_type(Sequence("item_id", 10, 2), "Sequence[Integer]")
    assert Sequence("item_id", 10, 2).increment == 2


def test_data_type() -> None:
    by_class = Sequence("item_id", data_type=BigInteger)
    assert_type(by_class, "Sequence[BigInteger]")
    by_instance = Sequence("item_id", start=1, data_type=BigInteger())
    assert_type(by_instance, "Sequence[BigInteger]")
    assert isinstance(by_class.data_type, BigInteger)
    assert isinstance(by_instance.data_type, BigInteger)


def test_use() -> None:
    sequence = Sequence("item_id")
    statement = select(sequence.next_value())
    dialect = psycopg2.dialect()
    assert "nextval('item_id')" in str(statement.compile(dialect=dialect))
    column = Column("id", Integer, sequence, primary_key=True)
    assert column.default is sequence
    server = Column("id", Integer, server_default=sequence.next_value())
    table = Table("item", MetaData(), server)
    ddl = str(CreateTable(table).compile(dialect=dialect))
    assert "DEFAULT nextval('item_id')" in ddl


if TYPE_CHECKING:
    Sequence()  # E
    Sequence(1)  # E
    Sequence("item_id", start="1")  # E
    Sequence("item_id", data_type=int)  # E
