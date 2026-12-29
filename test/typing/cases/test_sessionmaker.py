"""sessionmaker() with a class."""

import asyncio
from typing import TYPE_CHECKING

from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import async_scoped_session
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.orm import scoped_session
from sqlalchemy.orm import Session
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm.identity import WeakInstanceDict
from typing_extensions import assert_type


class CustomSession(Session):
    pass


class CustomAsyncSession(AsyncSession):
    pass


def test_session() -> None:
    engine = create_engine("sqlite://")
    assert_type(sessionmaker(engine)(), Session)
    assert_type(sessionmaker(engine, class_=Session)(), Session)
    custom = sessionmaker(engine, class_=CustomSession)
    assert_type(custom(), CustomSession)
    assert isinstance(custom(), CustomSession)
    with custom() as session:
        assert_type(session, CustomSession)
        assert_type(session.identity_map, WeakInstanceDict)
        assert len(session.identity_map) == 0
    assert scoped_session(custom)().bind is engine


def test_async_session() -> None:
    async def go() -> None:
        engine = create_async_engine("sqlite+aiosqlite://")
        maker = sessionmaker(engine, class_=AsyncSession)
        assert_type(maker(), AsyncSession)
        custom = sessionmaker(engine, class_=CustomAsyncSession)
        assert_type(custom(), CustomAsyncSession)
        async with custom() as session:
            assert_type(session, CustomAsyncSession)
            assert_type(session.identity_map, WeakInstanceDict)
            assert len(session.identity_map) == 0
        scoped = async_scoped_session(maker, asyncio.current_task)
        assert isinstance(scoped(), AsyncSession)
        await scoped.remove()
        await engine.dispose()

    asyncio.run(go())


if TYPE_CHECKING:
    sessionmaker(class_=int)  # E
