"""The status of a pool, and the attributes of exceptions."""

import sqlite3
from typing import Any
from typing import Dict
from typing import List
from typing import Optional
from typing import TYPE_CHECKING
from typing import Union

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import ForeignKey
from sqlalchemy import inspect
from sqlalchemy import MetaData
from sqlalchemy import Table
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.exc import IntegrityError
from sqlalchemy.exc import NoReferencedColumnError
from sqlalchemy.exc import NoReferencedTableError
from sqlalchemy.exc import OperationalError
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.pool import AssertionPool
from sqlalchemy.pool import NullPool
from sqlalchemy.pool import QueuePool
from sqlalchemy.pool import SingletonThreadPool
from sqlalchemy.pool import StaticPool
from sqlalchemy.pool.base import _ConnectionFairy
from sqlalchemy.pool.base import _ConnectionRecord
from typing_extensions import assert_type


def connect() -> Any:
    return sqlite3.connect(":memory:")


def test_queue_pool() -> None:
    pool = QueuePool(connect, pool_size=3)
    connection = pool.connect()
    assert_type(pool.size(), int)
    assert_type(pool.checkedin(), int)
    assert_type(pool.checkedout(), int)
    assert_type(pool.overflow(), int)
    assert_type(pool.timeout(), float)
    assert_type(pool.status(), str)
    assert_type(pool.recreate(), QueuePool)
    assert_type(pool.logging_name, "Optional[str]")
    assert pool.size() == 3 and pool.checkedout() == 1
    assert (
        pool.checkedin() + pool.checkedout() == pool.size() + pool.overflow()
    )
    assert pool.status().startswith("Pool size: 3")
    connection.close()


def test_other_pools() -> None:
    assert_type(NullPool(connect).status(), str)
    assert_type(NullPool(connect).recreate(), NullPool)
    assert_type(SingletonThreadPool(connect).size, int)
    assert_type(SingletonThreadPool(connect).status(), str)
    assert_type(SingletonThreadPool(connect).recreate(), SingletonThreadPool)
    assert_type(SingletonThreadPool(connect).connect(), _ConnectionFairy)
    assert_type(StaticPool(connect).status(), str)
    assert_type(StaticPool(connect).recreate(), StaticPool)
    assert_type(StaticPool(connect).connection, _ConnectionRecord)
    assert_type(AssertionPool(connect).status(), str)
    assert_type(AssertionPool(connect).recreate(), AssertionPool)
    assert SingletonThreadPool(connect, pool_size=2).size == 2


def test_connection_record() -> None:
    record = StaticPool(connect).connection
    assert_type(
        _ConnectionRecord.checkout(StaticPool(connect)), _ConnectionFairy
    )
    assert_type(record.info, "Dict[Any, Any]")
    assert_type(record.record_info, "Dict[Any, Any]")
    assert_type(record.in_use, bool)
    assert_type(record.starttime, float)
    assert_type(record.last_connect_time, float)
    record.info["a"] = 1
    assert record.info == {"a": 1}


def test_isolation_level() -> None:
    engine = create_engine("sqlite://")
    with engine.connect() as connection:
        assert_type(connection.get_isolation_level(), str)
        assert_type(connection.default_isolation_level, str)
        assert connection.get_isolation_level() == "SERIALIZABLE"


def test_view_definition() -> None:
    engine = create_engine("sqlite://")
    with engine.connect() as connection:
        connection.execute(text("CREATE VIEW a AS SELECT 1"))
        definition = inspect(connection).get_view_definition("a")
        assert_type(definition, "Union[str, Any]")
        # no check for None is needed, but it is possible
        assert definition.startswith("CREATE VIEW")
        assert inspect(connection).get_view_definition("b") is None


def test_dbapi_error() -> None:
    engine = create_engine("sqlite://")
    with engine.connect() as connection:
        try:
            connection.execute(text("SELECT a"))
        except DBAPIError as error:
            assert_type(error.statement, "Optional[str]")
            assert_type(error.hide_parameters, bool)
            assert_type(error.ismulti, "Optional[bool]")
            assert_type(error.detail, "List[str]")
            assert_type(error.connection_invalidated, bool)
            assert_type(error.code, str)
            assert isinstance(error, OperationalError)
            assert error.statement is not None
            assert error.statement.lower() == "select a"
            # the exception of the driver, its class is not known
            assert "no such column" in error.orig.args[0]
        else:
            assert False


def test_no_reference() -> None:
    table = Table("a", MetaData(), Column("b", ForeignKey("c.d")))
    try:
        next(iter(table.foreign_keys)).column
    except NoReferencedTableError as error:
        assert_type(error.table_name, str)
        assert error.table_name == "c"
    else:
        assert False
    assert_type(NoReferencedColumnError("a", "b", "c").table_name, str)
    assert_type(NoReferencedColumnError("a", "b", "c").column_name, str)


def test_code() -> None:
    assert_type(SQLAlchemyError("a").code, "Optional[str]")
    assert SQLAlchemyError("a", code="b").code == "b"


def log(error: IntegrityError) -> None:
    # can be None, when there is no connection for example
    error.statement.lower()  # E


if TYPE_CHECKING:
    size: str = QueuePool(connect).size()  # E
    QueuePool(connect).status().foo  # E
    NullPool(connect).recreate().size()  # E
    # the attribute of this class is not a method
    SingletonThreadPool(connect).size()  # E
