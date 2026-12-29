"""`sqlalchemy/sqlalchemy2-stubs#197`: arguments of run_sync()."""

import asyncio
from typing import List
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import inspect
from sqlalchemy import Integer
from sqlalchemy import select
from sqlalchemy import Table
from sqlalchemy import text
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import AsyncConnection
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.future import Connection as FutureConnection
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import registry
from sqlalchemy.orm import Session
from typing_extensions import assert_type

reg: registry = registry()


@reg.mapped
class User:
    __table__ = Table(
        "user", reg.metadata, Column("id", Integer, primary_key=True)
    )
    id: Mapped[int]


def add_users(session: Session, count: int, *, flush: bool = True) -> str:
    session.add_all([User() for _ in range(count)])
    if flush:
        session.flush()
    return "added"


def scalar(connection: Connection, value: int) -> List[int]:
    return [connection.execute(text(f"select {value}")).scalar_one()]


def table_names(connection: FutureConnection) -> List[str]:
    names: List[str] = inspect(connection).get_table_names()
    return names


def test_session() -> None:
    async def go() -> None:
        engine = create_async_engine("sqlite+aiosqlite://")
        async with AsyncSession(engine) as session:
            connection = await session.connection()
            await connection.run_sync(reg.metadata.create_all)
            result = await session.run_sync(add_users, 2)
            assert_type(result, str)
            assert result == "added"
            await session.run_sync(add_users, 1, flush=False)
            await session.run_sync(add_users, count=1, flush=True)
            users = await session.run_sync(
                lambda sync: sync.execute(select(User)).scalars().all()
            )
            assert len(users) == 4
        await engine.dispose()

    asyncio.run(go())


class CountSession(Session):
    def count(self) -> int:
        return len(self.execute(select(User)).all())


def count_users(session: CountSession, more: int = 0) -> int:
    return session.count() + more


def test_session_class() -> None:
    async def go() -> None:
        engine = create_async_engine("sqlite+aiosqlite://")
        async with engine.begin() as connection:
            await connection.run_sync(reg.metadata.create_all)
            async with AsyncSession(
                connection, sync_session_class=CountSession
            ) as session:
                await session.run_sync(add_users, 2)
                count = await session.run_sync(count_users)
                assert_type(count, int)
                assert count == 2
                assert await session.run_sync(count_users, more=1) == 3
        await engine.dispose()

    asyncio.run(go())


def test_connection() -> None:
    async def go() -> None:
        engine = create_async_engine("sqlite+aiosqlite://")
        async with engine.begin() as connection:
            await connection.run_sync(reg.metadata.create_all)
            await connection.run_sync(
                reg.metadata.create_all, checkfirst=False, tables=[]
            )
            values = await connection.run_sync(scalar, 5)
            assert_type(values, List[int])
            assert values == [5]
            names = await connection.run_sync(table_names)
            assert_type(names, List[str])
            assert names == ["user"]
            await connection.run_sync(reg.metadata.drop_all)
        await engine.dispose()

    asyncio.run(go())


if TYPE_CHECKING:

    async def rejected(
        session: AsyncSession, connection: AsyncConnection
    ) -> None:
        await session.run_sync(add_users, "2")  # E
        await session.run_sync(add_users)  # E
        await session.run_sync(add_users, 1, 2)  # E
        await session.run_sync(add_users, 1, commit=True)  # E
        # Pyrefly does not check the bound of the TypeVar for the session
        await session.run_sync(scalar, 1)  # E[mypy,mypy-plugin,pyright]
        await session.run_sync("add_users")  # E
        await session.run_sync(count_users, "1")  # E
        await connection.run_sync(scalar, "5")  # E
        await connection.run_sync(scalar)  # E
        await connection.run_sync(add_users, 1)  # E
        text_result: str = await connection.run_sync(scalar, 5)  # E
