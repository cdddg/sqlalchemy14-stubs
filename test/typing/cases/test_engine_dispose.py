"""`sqlalchemy/sqlalchemy2-stubs#243`: close parameter of dispose()."""

import asyncio
from typing import TYPE_CHECKING

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.ext.asyncio import AsyncEngine
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.future import create_engine as create_future_engine
from typing_extensions import assert_type


def test_engine() -> None:
    engine = create_engine("sqlite://")
    assert_type(engine, Engine)
    old_pool = engine.pool
    engine.dispose(close=False)
    assert engine.pool is not old_pool
    engine.dispose(False)
    engine.dispose(close=True)
    engine.dispose()


def test_future_engine() -> None:
    engine = create_future_engine("sqlite://")
    engine.dispose(close=False)


def test_async_engine() -> None:
    async def go() -> None:
        engine = create_async_engine("sqlite+aiosqlite://")
        await engine.dispose()
        engine.sync_engine.dispose(close=False)

    asyncio.run(go())


if TYPE_CHECKING:

    def rejected(engine: Engine) -> None:
        engine.dispose(close="no")  # E
        engine.dispose(True, True)  # E
        engine.dispose(closed=False)  # E

    async def rejected_async(engine: AsyncEngine) -> None:
        # AsyncEngine.dispose() of SQLAlchemy 1.4 does not have the parameter
        await engine.dispose(close=False)  # E
