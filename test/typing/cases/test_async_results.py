"""partitions(), bind_arguments and get_bind() with asyncio."""

import asyncio
from typing import Any
from typing import List
from typing import Mapping
from typing import TYPE_CHECKING
from typing import Union

from sqlalchemy import Column
from sqlalchemy import insert
from sqlalchemy import Integer
from sqlalchemy import select
from sqlalchemy import Table
from sqlalchemy.engine import Connection
from sqlalchemy.engine import Engine
from sqlalchemy.ext.asyncio import async_scoped_session
from sqlalchemy.ext.asyncio import AsyncEngine
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import registry
from sqlalchemy.orm import sessionmaker
from typing_extensions import assert_type

reg: registry = registry()


@reg.mapped
class User:
    __table__ = Table(
        "user", reg.metadata, Column("id", Integer, primary_key=True)
    )
    id: Mapped[int]


async def engine_with_users() -> AsyncEngine:
    engine = create_async_engine("sqlite+aiosqlite://")
    async with engine.begin() as connection:
        await connection.run_sync(reg.metadata.create_all)
        await connection.execute(
            insert(User), [{"id": 1}, {"id": 2}, {"id": 3}]
        )
    return engine


def test_partitions() -> None:
    async def go() -> None:
        engine = await engine_with_users()
        stmt = select(User.id)
        async with AsyncSession(engine) as session:
            sizes = []
            async for rows in (await session.stream(stmt)).partitions(2):
                assert_type(rows, List[Any])
                sizes.append(len(rows))
            assert sizes == [2, 1]
            numbers = []
            result = await session.stream_scalars(select(User))
            async for part in result.partitions(2):
                assert_type(part, List[User])
                numbers.append([user.id for user in part])
            assert numbers == [[1, 2], [3]]
            names: List[Any] = []
            mappings = (await session.stream(stmt)).mappings()
            async for maps in mappings.partitions():
                assert_type(maps, List[Mapping[Any, Any]])
                names.extend(row["id"] for row in maps)
            assert names == [1, 2, 3]
        await engine.dispose()

    asyncio.run(go())


def test_bind_arguments() -> None:
    async def go() -> None:
        engine = await engine_with_users()
        stmt = select(User)
        arguments = {"mapper": User}
        async with AsyncSession(engine) as session:
            result = await session.scalars(stmt, bind_arguments=arguments)
            users = result.all()
            assert_type(users, List[User])
            assert [user.id for user in users] == [1, 2, 3]
            stream = await session.stream_scalars(
                stmt, bind_arguments=arguments
            )
            streamed = await stream.all()
            assert_type(streamed, List[User])
            assert streamed == users
        await engine.dispose()

    asyncio.run(go())


def test_get_bind() -> None:
    async def go() -> None:
        engine = create_async_engine("sqlite+aiosqlite://")
        async with AsyncSession(engine) as session:
            assert_type(session.get_bind(), Union[Connection, Engine])
            assert session.get_bind() is engine.sync_engine
            other = create_async_engine("sqlite+aiosqlite://").sync_engine
            assert session.get_bind(bind=other) is other
        factory = sessionmaker(engine, class_=AsyncSession)
        scoped = async_scoped_session(factory, asyncio.current_task)
        assert_type(scoped.get_bind(), Union[Connection, Engine])
        assert scoped.get_bind() is engine.sync_engine
        await scoped.remove()
        await engine.dispose()

    asyncio.run(go())


if TYPE_CHECKING:

    async def check(session: AsyncSession, engine: AsyncEngine) -> None:
        await (await session.stream(select(User))).partitions(2)  # E
        await session.scalars(select(User), bind_arguments=1)  # E
        session.get_bind(bind=engine)  # E
        session.get_bind().sync_engine  # E
        # scopefunc is required
        async_scoped_session(lambda: session)  # E
