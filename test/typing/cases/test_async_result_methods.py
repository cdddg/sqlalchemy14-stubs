"""Every method of the results of asyncio."""

import asyncio
from typing import Any
from typing import Awaitable
from typing import Callable
from typing import List
from typing import Mapping
from typing import Optional
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import insert
from sqlalchemy import Integer
from sqlalchemy import select
from sqlalchemy import Table
from sqlalchemy.engine import Row
from sqlalchemy.engine.result import FrozenResult
from sqlalchemy.engine.result import RMKeyView
from sqlalchemy.ext.asyncio import AsyncMappingResult
from sqlalchemy.ext.asyncio import AsyncResult
from sqlalchemy.ext.asyncio import AsyncScalarResult
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import registry
from typing_extensions import assert_type

reg: registry = registry()


@reg.mapped
class User:
    __table__ = Table(
        "user", reg.metadata, Column("id", Integer, primary_key=True)
    )
    id: Mapped[int]


ALL = select(User).order_by(User.id)
ONE = select(User).where(User.id == 1)
NONE = select(User).where(User.id == 0)


def run(go: Callable[[AsyncSession], Awaitable[None]]) -> None:
    async def main() -> None:
        engine = create_async_engine("sqlite+aiosqlite://")
        async with engine.begin() as connection:
            await connection.run_sync(reg.metadata.create_all)
            await connection.execute(
                insert(User), [{"id": 1}, {"id": 2}, {"id": 3}]
            )
        async with AsyncSession(engine) as session:
            await go(session)
        await engine.dispose()

    asyncio.run(main())


def test_result() -> None:
    async def go(session: AsyncSession) -> None:
        result = await session.stream(ALL)
        assert_type(result, "AsyncResult[User]")
        assert_type(result.keys(), RMKeyView)
        assert list(result.keys()) == ["User"]
        assert_type(result.closed, bool)
        rows = await result.fetchmany(1)
        assert_type(rows, List[Row])
        assert [row[0].id for row in rows] == [1]
        rest = await result.all()
        assert_type(rest, List[Row])
        assert [row[0].id for row in rest] == [2, 3]
        await result.close()

        row = await (await session.stream(ALL)).fetchone()
        assert_type(row, Optional[Row])
        assert row is not None and row[0].id == 1
        first = await (await session.stream(ALL)).first()
        assert_type(first, Optional[Row])
        assert first is not None and first[0].id == 1
        one = await (await session.stream(ONE)).one()
        assert_type(one, Row)
        assert one[0].id == 1
        no_row = await (await session.stream(NONE)).one_or_none()
        assert_type(no_row, Optional[Row])
        assert no_row is None

        async for item in await session.stream(ONE):
            assert_type(item, Row)
            assert item[0].id == 1

        unique = (await session.stream(ONE)).unique(id)
        assert_type(unique, "AsyncResult[User]")
        assert len(await unique.all()) == 1
        two = select(User.id, User.id + 1).where(User.id == 1)
        columns = (await session.stream(two)).columns(1)
        assert_type(columns, AsyncResult)
        assert await columns.all() == [(2,)]

    run(go)


def test_scalars() -> None:
    async def go(session: AsyncSession) -> None:
        result = (await session.stream(ALL)).scalars()
        assert_type(result, "AsyncScalarResult[User]")
        users = await result.fetchmany(1)
        assert_type(users, List[User])
        assert [user.id for user in users] == [1]
        rest = await result.fetchall()
        assert_type(rest, List[User])
        assert [user.id for user in rest] == [2, 3]
        await result.close()

        every = await (await session.stream_scalars(ALL)).all()
        assert_type(every, List[User])
        assert len(every) == 3
        first = await (await session.stream_scalars(ALL)).first()
        assert_type(first, Optional[User])
        assert first is not None and first.id == 1
        one = await (await session.stream_scalars(ONE)).one()
        assert_type(one, User)
        assert one.id == 1
        no_user = await (await session.stream_scalars(NONE)).one_or_none()
        assert_type(no_user, Optional[User])
        assert no_user is None

        async for user in await session.stream_scalars(ONE):
            assert_type(user, User)
            assert user.id == 1

        unique = (await session.stream_scalars(ONE)).unique(id)
        assert_type(unique, "AsyncScalarResult[User]")
        assert len(await unique.all()) == 1
        by_index = (await session.stream(ONE)).scalars(0)
        assert_type(by_index, AsyncScalarResult)
        assert len(await by_index.all()) == 1

    run(go)


def test_mappings() -> None:
    async def go(session: AsyncSession) -> None:
        async def mappings(stmt: Any) -> AsyncMappingResult:
            result = (await session.stream(stmt)).mappings()
            assert_type(result, AsyncMappingResult)
            return result

        result = await mappings(select(User.id).order_by(User.id))
        assert_type(result.keys(), RMKeyView)
        assert list(result.keys()) == ["id"]
        rows = await result.fetchmany(1)
        assert_type(rows, List[Mapping[Any, Any]])
        assert [row["id"] for row in rows] == [1]
        rest = await result.fetchall()
        assert_type(rest, List[Mapping[Any, Any]])
        assert [row["id"] for row in rest] == [2, 3]
        await result.close()

        every = await (await mappings(ALL)).all()
        assert_type(every, List[Mapping[Any, Any]])
        assert len(every) == 3
        row = await (await mappings(ALL)).fetchone()
        assert_type(row, Optional[Mapping[Any, Any]])
        assert row is not None and row["User"].id == 1
        first = await (await mappings(ALL)).first()
        assert_type(first, Optional[Mapping[Any, Any]])
        assert first is not None and first["User"].id == 1
        one = await (await mappings(ONE)).one()
        assert_type(one, Mapping[Any, Any])
        assert one["User"].id == 1
        no_row = await (await mappings(NONE)).one_or_none()
        assert_type(no_row, Optional[Mapping[Any, Any]])
        assert no_row is None

        async for item in await mappings(ONE):
            assert_type(item, Mapping[Any, Any])
            assert item["User"].id == 1

        unique = (await mappings(ONE)).unique(lambda row: 1)
        assert_type(unique, AsyncMappingResult)
        assert len(await unique.all()) == 1
        two = select(User.id, (User.id + 1).label("next")).where(User.id == 1)
        columns = (await mappings(two)).columns("next")
        assert_type(columns, AsyncMappingResult)
        assert await columns.all() == [{"next": 2}]
        assert [
            len(part) async for part in (await mappings(ALL)).partitions(2)
        ] == [2, 1]

    run(go)


if TYPE_CHECKING:

    async def rejected(
        result: AsyncResult[User],
        scalars: AsyncScalarResult[User],
        mappings: AsyncMappingResult,
    ) -> None:
        # these four have a bug in SQLAlchemy 1.4 and always fail at runtime
        assert_type(await result.freeze(), FrozenResult)
        assert_type(await result.scalar(), Optional[User])
        assert_type(await result.scalar_one(), User)
        assert_type(await result.scalar_one_or_none(), Optional[User])
        result.first()[0]  # E
        scalars.first().id  # E
        mappings.first()["id"]  # E
        for row in result:  # E
            pass
        (await scalars.first()).id  # E
        # only a synchronous Result has it
        result.merge(result)  # E
