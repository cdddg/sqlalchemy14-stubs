"""Every method of AsyncSession and async_scoped_session."""

import asyncio
from typing import Any
from typing import Awaitable
from typing import Callable
from typing import Optional
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import insert
from sqlalchemy import Integer
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy import text
from sqlalchemy.engine import CursorResult
from sqlalchemy.engine import Result
from sqlalchemy.engine import ScalarResult
from sqlalchemy.ext.asyncio import async_scoped_session
from sqlalchemy.ext.asyncio import AsyncConnection
from sqlalchemy.ext.asyncio import AsyncEngine
from sqlalchemy.ext.asyncio import AsyncResult
from sqlalchemy.ext.asyncio import AsyncScalarResult
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.ext.asyncio import AsyncSessionTransaction
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.orm import registry
from sqlalchemy.orm import selectinload
from sqlalchemy.orm import Session
from sqlalchemy.orm import sessionmaker
from typing_extensions import assert_type

reg: registry = registry()


@reg.mapped
class User:
    __tablename__ = "user"
    id = Column(Integer, primary_key=True)
    name = Column(String)


OPTIONS = {"populate_existing": True}
BIND = {"mapper": User}


def run(go: Callable[[AsyncEngine], Awaitable[None]]) -> None:
    async def main() -> None:
        engine = create_async_engine("sqlite+aiosqlite://")
        async with engine.begin() as connection:
            await connection.run_sync(reg.metadata.create_all)
            await connection.execute(
                insert(User), [{"id": 1, "name": "a"}, {"id": 2, "name": "b"}]
            )
        await go(engine)
        await engine.dispose()

    asyncio.run(main())


def scoped(engine: AsyncEngine) -> "async_scoped_session":
    factory = sessionmaker(engine, class_=AsyncSession)
    return async_scoped_session(factory, scopefunc=asyncio.current_task)


def test_execute() -> None:
    async def go(engine: AsyncEngine) -> None:
        one = select(User).where(User.id == 1)
        raw = text("select name from user where id = :id")
        first = {"id": 1}
        async with AsyncSession(engine) as session:
            result = await session.execute(one, {}, OPTIONS, BIND)
            assert_type(result, "Result[User]")
            assert result.scalar_one().name == "a"
            rows = await session.execute(raw, first, {}, {})
            assert_type(rows, Result)
            assert rows.all() == [("a",)]
            inserted = await session.execute(insert(User), {"id": 3}, {}, BIND)
            assert_type(inserted, CursorResult)
            assert inserted.rowcount == 1

            user = await session.scalar(one, {}, OPTIONS, BIND)
            assert_type(user, Optional[User])
            assert user is not None and user.name == "a"
            assert await session.scalar(raw, first, {}, {}) == "a"

            users = await session.scalars(one, {}, OPTIONS, BIND)
            assert_type(users, "ScalarResult[User]")
            assert users.all() == [user]
            names = await session.scalars(raw, first, {}, {})
            assert_type(names, ScalarResult)
            assert names.all() == ["a"]

            stream = await session.stream(one, {}, OPTIONS, BIND)
            assert_type(stream, "AsyncResult[User]")
            assert len(await stream.all()) == 1
            raw_stream = await session.stream(raw, first, {}, {})
            assert_type(raw_stream, AsyncResult)
            assert await raw_stream.all() == [("a",)]

            scalars = await session.stream_scalars(one, {}, OPTIONS, BIND)
            assert_type(scalars, "AsyncScalarResult[User]")
            assert await scalars.all() == [user]
            raw_scalars = await session.stream_scalars(raw, first, {}, {})
            assert_type(raw_scalars, AsyncScalarResult)
            assert await raw_scalars.all() == ["a"]

    run(go)


def test_objects() -> None:
    async def go(engine: AsyncEngine) -> None:
        async with AsyncSession(engine) as session:
            user = await session.get(User, 1)
            assert_type(user, Optional[User])
            assert user is not None
            again = await session.get(
                User,
                (1,),
                options=[selectinload("*")],
                populate_existing=True,
                with_for_update=True,
                identity_token=None,
            )
            assert again is user
            assert_type(await session.refresh(user), None)
            await session.refresh(user, ["name"], with_for_update=True)
            merged = await session.merge(User(), load=True, options=[])
            assert_type(merged, User)
            assert_type(await session.flush(), None)
            await session.flush([merged])
            assert merged.id == 3
            assert_type(await session.delete(user), None)
            assert_type(await session.commit(), None)
            assert await session.get(User, 1) is None

    run(go)


def test_transactions() -> None:
    async def go(engine: AsyncEngine) -> None:
        session = AsyncSession(engine)
        async with session as entered:
            assert_type(entered, AsyncSession)
            assert entered is session
        async with session.begin() as transaction:
            assert_type(transaction, AsyncSessionTransaction)
            assert_type(transaction.is_active, bool)
            assert transaction.is_active
            nested = await session.begin_nested()
            assert_type(nested, AsyncSessionTransaction)
            assert nested.nested
            outer = await nested.commit()
            assert_type(outer, Optional[AsyncSessionTransaction])
            again = await session.begin_nested().start()
            assert_type(again, AsyncSessionTransaction)
            outer = await again.rollback()
            assert_type(outer, Optional[AsyncSessionTransaction])
        connection = await session.connection()
        assert_type(connection, AsyncConnection)
        assert connection.engine == engine
        assert_type(await session.rollback(), None)
        assert_type(await session.close(), None)
        assert_type(await session.invalidate(), None)
        other = AsyncSessionTransaction(session, nested=False)
        assert_type(other.session, AsyncSession)

    run(go)


def test_arguments() -> None:
    async def go(engine: AsyncEngine) -> None:
        session = AsyncSession(engine, {User: engine}, Session, future=True)
        assert_type(session.sync_session, Session)
        assert await session.get(User, 1) is not None
        await session.close()
        async with engine.connect() as connection:
            async with AsyncSession(connection) as other:
                assert await other.get(User, 1) is not None

    run(go)


def test_scoped() -> None:
    async def go(engine: AsyncEngine) -> None:
        session = scoped(engine)
        assert_type(session(), AsyncSession)
        assert session() is session()
        session.add(User())
        assert_type(await session.flush(), None)
        user = await session.get(User, 3)
        assert_type(user, Optional[User])
        assert user is not None
        assert_type(await session.commit(), None)
        assert_type(await session.remove(), None)

    run(go)


if TYPE_CHECKING:

    async def rejected(session: AsyncSession, engine: AsyncEngine) -> None:
        session.scalars(select(User)).all()  # E
        session.get(User, 1).name  # E
        await session.execute("select 1")  # E
        await session.scalar("select 1")  # E
        await session.scalars("select 1")  # E
        await session.stream_scalars("select 1")  # E
        # only a synchronous Session has it
        await session.get(User, 1, execution_options={})  # E
        with session.begin():  # E
            pass
        AsyncSession("sqlite+aiosqlite://")  # E
        AsyncSession(sync_session_class=AsyncSession)  # E

        # without await, this is a coroutine and not the result
        session.scalar(text("select 1")).real  # E
        assert_type(await session.scalar(text("select 1")), Any)

    async def any_statement(session: AsyncSession, statement: Any) -> None:
        # stream() accepts everything, because of Query
        await session.stream(statement)
        # this has a bug in SQLAlchemy 1.4 and always fails at runtime
        assert_type(await AsyncSession.close_all(), None)
