"""`sqlalchemy/sqlalchemy2-stubs#169`: options parameter of merge()."""

import asyncio
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import Integer
from sqlalchemy import Table
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import registry
from sqlalchemy.orm import Session
from sqlalchemy.orm import undefer
from typing_extensions import assert_type

reg: registry = registry()


@reg.mapped
class User:
    __table__ = Table(
        "user", reg.metadata, Column("id", Integer, primary_key=True)
    )
    id: Mapped[int]


def test_session() -> None:
    engine = create_engine("sqlite://")
    reg.metadata.create_all(engine)
    with Session(engine) as session:
        user = session.merge(User(), options=[undefer("*")])
        assert_type(user, User)
        session.commit()
        assert_type(session.merge(user, load=False), User)
        assert_type(session.merge(user, load=False, options=[]), User)


def test_async_session() -> None:
    async def go() -> None:
        engine = create_async_engine("sqlite+aiosqlite://")
        async with engine.begin() as connection:
            await connection.run_sync(reg.metadata.create_all)
        async with AsyncSession(engine) as session:
            user = await session.merge(User(), options=[undefer("*")])
            assert_type(user, User)
            await session.commit()
            assert_type(await session.merge(user, load=False), User)
        await engine.dispose()

    asyncio.run(go())


if TYPE_CHECKING:

    def rejected(session: Session) -> None:
        session.merge(User(), options=1)  # E
        session.merge(User(), load="yes")  # E
        session.merge(User(), option=[])  # E
        session.merge()  # E

    async def rejected_async(session: AsyncSession) -> None:
        await session.merge(User(), options=1)  # E
        await session.merge(User(), option=[])  # E
