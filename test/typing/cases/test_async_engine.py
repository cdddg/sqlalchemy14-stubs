"""Every method of AsyncEngine, AsyncConnection and AsyncTransaction."""

import asyncio
from typing import Any
from typing import Awaitable
from typing import Callable
from typing import MutableMapping
from typing import Optional
from typing import TYPE_CHECKING
from typing import Union

from sqlalchemy import select
from sqlalchemy import text
from sqlalchemy.engine import CursorResult
from sqlalchemy.engine import Result
from sqlalchemy.engine import ScalarResult
from sqlalchemy.ext.asyncio import async_engine_from_config
from sqlalchemy.ext.asyncio import AsyncConnection
from sqlalchemy.ext.asyncio import AsyncEngine
from sqlalchemy.ext.asyncio import AsyncResult
from sqlalchemy.ext.asyncio import AsyncScalarResult
from sqlalchemy.ext.asyncio import AsyncTransaction
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.future import Connection
from sqlalchemy.future import Engine
from typing_extensions import assert_type

RAW = text("select :a")
ONE = {"a": 1}


def run(go: Callable[[AsyncEngine], Awaitable[None]]) -> None:
    async def main() -> None:
        engine = create_async_engine("sqlite+aiosqlite://")
        await go(engine)
        assert_type(await engine.dispose(), None)

    asyncio.run(main())


def test_engine() -> None:
    async def go(engine: AsyncEngine) -> None:
        assert_type(engine, AsyncEngine)
        assert_type(engine.sync_engine, Engine)
        assert_type(engine.engine, Engine)
        assert engine.engine is engine.sync_engine
        config = async_engine_from_config(
            {"db.url": "sqlite+aiosqlite://"}, "db.", echo=False
        )
        assert_type(config, AsyncEngine)
        assert config.url == engine.url
        same = AsyncEngine(engine.sync_engine)
        assert_type(same == engine, bool)
        assert same == engine
        assert_type(same != engine, bool)
        assert not same != engine
        assert_type(hash(same), int)
        assert_type(same.__hash__(), int)
        options = engine.execution_options(a=1)
        assert_type(options, AsyncEngine)
        assert options.get_execution_options()["a"] == 1
        connection = engine.connect()
        assert_type(connection, AsyncConnection)
        raw = await engine.raw_connection()
        raw.close()
        async with engine.begin() as begun:
            assert_type(begun, AsyncConnection)
            assert_type(begun.in_transaction(), bool)
            assert begun.in_transaction()
        assert_type(await engine.begin(), AsyncConnection)
        assert_type(await engine.begin().start(), AsyncConnection)

    run(go)


def test_execute() -> None:
    async def go(engine: AsyncEngine) -> None:
        async with engine.connect() as connection:
            result = await connection.execute(RAW, ONE, {})
            assert_type(result, CursorResult)
            assert result.all() == [(1,)]
            driver = await connection.exec_driver_sql("select ?", (1,), {})
            assert_type(driver, Result)
            assert driver.all() == [(1,)]
            assert await connection.scalar(RAW, ONE, {}) == 1
            scalars = await connection.scalars(RAW, ONE, {})
            assert_type(scalars, ScalarResult)
            assert scalars.all() == [1]
            stream = await connection.stream(RAW, ONE, {})
            assert_type(stream, AsyncResult)
            assert await stream.all() == [(1,)]
            stream_scalars = await connection.stream_scalars(RAW, ONE, {})
            assert_type(stream_scalars, AsyncScalarResult)
            assert await stream_scalars.all() == [1]

    run(go)


def test_connection() -> None:
    async def go(engine: AsyncEngine) -> None:
        connection = await engine.connect()
        assert_type(connection, AsyncConnection)
        # it is only None before the connection is started
        assert engine.connect().sync_connection is None
        assert_type(connection.sync_connection, Union[Connection, Any])
        assert connection.sync_connection.in_transaction() is False
        # a check is possible
        assert connection.sync_connection is not None
        assert_type(connection.closed, bool)
        assert_type(connection.invalidated, bool)
        assert_type(connection.info, MutableMapping[Any, Any])
        assert connection.info == {}
        assert_type(connection.default_isolation_level, str)
        assert connection.default_isolation_level == "SERIALIZABLE"
        assert await connection.get_isolation_level() == "SERIALIZABLE"
        # it has no argument in SQLAlchemy 1.4, and returns the level
        assert await connection.set_isolation_level() == "SERIALIZABLE"
        assert await connection.get_raw_connection() is not None
        same = await connection.execution_options(a=1)
        assert_type(same, AsyncConnection)
        assert same is connection
        assert_type(await connection.rollback(), None)
        assert_type(await connection.commit(), None)
        assert_type(await connection.invalidate(), None)
        await connection.invalidate(ValueError())
        assert_type(await connection.close(), None)
        assert connection.closed
        other = AsyncConnection(engine, None)
        assert_type(await other.start(), AsyncConnection)
        await other.close()

    run(go)


def test_transaction() -> None:
    async def go(engine: AsyncEngine) -> None:
        async with engine.connect() as connection:
            assert_type(
                connection.get_transaction(), Optional[AsyncTransaction]
            )
            transaction = await connection.begin()
            assert_type(transaction, AsyncTransaction)
            assert connection.get_transaction() == transaction
            assert_type(transaction.is_valid, bool)
            assert_type(transaction.is_active, bool)
            assert transaction.is_valid and transaction.is_active
            nested = await connection.begin_nested()
            assert_type(nested, AsyncTransaction)
            assert_type(connection.in_nested_transaction(), bool)
            assert connection.in_nested_transaction()
            current = connection.get_nested_transaction()
            assert_type(current, Optional[AsyncTransaction])
            assert current == nested
            assert_type(await nested.commit(), None)
            assert_type(await transaction.rollback(), None)
            async with connection.begin() as entered:
                assert_type(entered, AsyncTransaction)
            started = await AsyncTransaction(connection, False).start()
            assert_type(started, AsyncTransaction)
            assert_type(started.connection, AsyncConnection)
            assert_type(await started.close(), None)

    run(go)


if TYPE_CHECKING:

    async def rejected(engine: AsyncEngine) -> None:
        with engine.connect():  # E
            pass
        async with engine.engine.begin():  # E
            pass
        with engine.begin():  # E
            pass
        connection = await engine.connect()
        connection.sync_connection.no_such_method()  # E
        wrong: int = connection.sync_connection  # E
        connection.execute(RAW).all()  # E
        await connection.execute("select 1")  # E
        await connection.scalar("select 1")  # E
        await connection.scalars("select 1")  # E
        await connection.stream("select 1")  # E
        await connection.stream_scalars("select 1")  # E
        await connection.exec_driver_sql(select(1))  # E
        (await connection.begin()).commit().real  # E
        AsyncEngine(engine)  # E

        # without await, this is a coroutine and not the result
        connection.start().closed  # E
        connection.execution_options(a=1).closed  # E
        connection.get_raw_connection().cursor  # E
        connection.get_isolation_level().upper  # E
        connection.set_isolation_level().upper  # E
        connection.scalar(RAW).real  # E
        connection.begin().start().is_active  # E
        engine.raw_connection().cursor  # E
        engine.begin().start().closed  # E
        assert_type(await connection.get_isolation_level(), str)
        assert_type(await connection.set_isolation_level(), Any)
        assert_type(await connection.scalar(RAW), Any)
