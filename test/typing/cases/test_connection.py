"""Methods of an engine, a connection and a transaction."""

from typing import Any
from typing import List
from typing import Literal
from typing import Mapping
from typing import MutableMapping
from typing import Optional
from typing import TYPE_CHECKING
from typing import Union

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import engine_from_config
from sqlalchemy import Integer
from sqlalchemy import MetaData
from sqlalchemy import select
from sqlalchemy import Table
from sqlalchemy.engine import Connection
from sqlalchemy.engine import CursorResult
from sqlalchemy.engine import Engine
from sqlalchemy.engine import NestedTransaction
from sqlalchemy.engine import ScalarResult
from sqlalchemy.engine import Transaction
from sqlalchemy.engine import URL
from sqlalchemy.engine.base import OptionEngine
from sqlalchemy.pool import StaticPool
from typing_extensions import assert_type

metadata = MetaData()
user = Table("user", metadata, Column("id", Integer, primary_key=True))


def test_transaction() -> None:
    connection = create_engine("sqlite://").connect()
    assert_type(connection.get_transaction(), "Optional[Transaction]")
    assert_type(
        connection.get_nested_transaction(), "Optional[NestedTransaction]"
    )
    assert_type(connection.in_transaction(), bool)
    assert_type(connection.in_nested_transaction(), bool)
    assert connection.get_transaction() is None
    transaction = connection.begin()
    assert_type(transaction, Transaction)
    assert_type(transaction.is_active, bool)
    assert_type(transaction.is_valid, bool)
    assert transaction.connection is connection
    assert transaction.is_active and transaction.is_valid
    with connection.begin_nested() as nested:
        assert_type(nested, NestedTransaction)
        assert_type(nested.is_active, bool)
        assert nested.connection is connection
        assert connection.in_nested_transaction()
    transaction.rollback()
    assert not connection.in_transaction()
    with connection.begin() as other:
        assert_type(other, Transaction)
        other.commit()
    connection.begin().close()


def test_connection() -> None:
    engine = create_engine("sqlite://")
    with engine.connect() as connection:
        assert_type(connection, Connection)
        assert_type(connection.engine, Engine)
        assert_type(connection.closed, bool)
        assert_type(connection.invalidated, bool)
        assert_type(connection.info, "MutableMapping[Any, Any]")
        assert_type(connection.dialect.name, str)
        assert_type(connection.default_isolation_level, str)
        assert_type(connection.get_isolation_level(), str)
        assert_type(connection.get_execution_options(), "Mapping[Any, Any]")
        assert_type(
            connection.execution_options(stream_results=True), Connection
        )
        assert_type(connection.schema_for_object(user), "Optional[str]")
        assert connection.schema_for_object(user) is None
        connection.info["a"] = 1
        metadata.create_all(connection)
        assert_type(connection.execute(select(user)), CursorResult)
        assert_type(
            connection.execute(user.insert(), [{"id": 1}, {"id": 2}]),
            CursorResult,
        )
        assert_type(connection.scalar(select(user)), Any)
        assert_type(connection.scalars(select(user)), "ScalarResult[Any]")
        assert_type(connection.exec_driver_sql("SELECT 1"), CursorResult)
        assert connection.scalars(select(user)).all() == [1, 2]


def test_execution_options_of_a_connection() -> None:
    engine = create_engine("sqlite://").execution_options(
        schema_translate_map={None: "other"}
    )
    with engine.connect() as connection:
        assert connection.schema_for_object(user) == "other"


def test_engine() -> None:
    engine = create_engine("sqlite://", echo=False, poolclass=StaticPool)
    assert_type(engine, Engine)
    assert_type(engine.name, str)
    assert_type(engine.driver, str)
    assert_type(engine.engine, Engine)
    assert_type(engine.url, URL)
    assert_type(engine.echo, "Optional[Union[bool, Literal['debug']]]")
    assert_type(engine.execution_options(a=1), OptionEngine)
    assert_type(engine.get_execution_options(), "Mapping[Any, Any]")
    with engine.begin() as connection:
        assert_type(connection, Connection)
        metadata.create_all(connection)
    assert_type(engine.execute(select(user)), CursorResult)
    assert_type(engine.scalar(select(user)), Any)
    assert_type(engine.table_names(), "List[str]")
    assert_type(engine.has_table("user"), bool)
    assert engine.table_names() == ["user"]
    assert (engine.name, engine.driver) == ("sqlite", "pysqlite")
    engine.dispose()


def test_engine_from_config() -> None:
    config = {"sqlalchemy.url": "sqlite://", "sqlalchemy.echo": "false"}
    assert_type(engine_from_config(config), Engine)
    engine = engine_from_config({"db.url": "sqlite://"}, prefix="db.")
    assert isinstance(engine, Engine)


if TYPE_CHECKING:
    connection = create_engine("sqlite://").connect()
    connection.begin().is_active()  # E
    connection.closed()  # E
    connection.schema_for_object(user).upper()  # E
    connection.get_transaction().commit()  # E
    create_engine("sqlite://").has_table(user)  # E
