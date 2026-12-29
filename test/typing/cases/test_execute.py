"""The result of execute() for INSERT, UPDATE and DELETE."""

import asyncio
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import delete
from sqlalchemy import insert
from sqlalchemy import Integer
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy import text
from sqlalchemy import update
from sqlalchemy.engine import CursorResult
from sqlalchemy.engine import Result
from sqlalchemy.ext.asyncio import async_scoped_session
from sqlalchemy.ext.asyncio import AsyncConnection
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.future import create_engine as create_future_engine
from sqlalchemy.orm import registry
from sqlalchemy.orm import scoped_session
from sqlalchemy.orm import Session
from sqlalchemy.orm import sessionmaker
from typing_extensions import assert_type

reg: registry = registry()


@reg.mapped
class User:
    __tablename__ = "user"
    id = Column(Integer, primary_key=True)
    name = Column(String)


def check_session(session: Session) -> None:
    result = session.execute(insert(User).values(id=1, name="a"))
    assert_type(result, CursorResult)
    assert isinstance(result, CursorResult)
    assert result.rowcount == 1
    assert result.inserted_primary_key == (1,)
    result = session.execute(update(User).values(name="b"))
    assert_type(result, CursorResult)
    assert result.rowcount == 1
    result = session.execute(
        update(User).where(User.id == 1), {"name": "c"}, bind_arguments={}
    )
    assert isinstance(result, CursorResult)
    many = session.execute(insert(User), [{"id": 2}, {"id": 3}])
    assert_type(many, CursorResult)
    session.execute(insert(User).values(id=4))
    fetched = session.execute(
        delete(User).where(User.id > 1),
        execution_options={"synchronize_session": "fetch"},
    )
    assert_type(fetched, CursorResult)
    assert fetched.rowcount == 3


def test_session() -> None:
    engine = create_engine("sqlite://")
    reg.metadata.create_all(engine)
    with Session(engine) as session:
        check_session(session)


def test_scoped_session() -> None:
    engine = create_engine("sqlite://")
    reg.metadata.create_all(engine)
    session = scoped_session(sessionmaker(engine))
    result = session.execute(insert(User).values(id=1))
    assert_type(result, CursorResult)
    assert result.rowcount == 1
    session.remove()


def test_select() -> None:
    engine = create_engine("sqlite://")
    reg.metadata.create_all(engine)
    with Session(engine) as session:
        result = session.execute(select(User))
        assert_type(result, "Result[User]")
        assert not isinstance(result, CursorResult)
        assert result.scalars().all() == []
        assert_type(session.execute(text("SELECT 1")), Result)


def test_connection() -> None:
    with create_future_engine("sqlite://").connect() as connection:
        reg.metadata.create_all(connection)
        result = connection.execute(insert(User).values(id=1))
        assert_type(result, CursorResult)
        assert result.rowcount == 1
        assert isinstance(connection.execute(select(User.id)), CursorResult)


def test_async() -> None:
    async def check_connection(connection: AsyncConnection) -> None:
        result = await connection.execute(insert(User).values(id=5))
        assert_type(result, CursorResult)
        assert isinstance(result, CursorResult)
        assert result.rowcount == 1

    async def check_async_session(session: AsyncSession) -> None:
        result = await session.execute(update(User).values(name="a"))
        assert_type(result, CursorResult)
        assert isinstance(result, CursorResult)
        assert result.rowcount == 1
        users = await session.execute(select(User))
        assert_type(users, "Result[User]")
        assert len(users.scalars().all()) == 1
        removed = await session.execute(delete(User), None, {})
        assert_type(removed, CursorResult)
        assert removed.rowcount == 1

    async def main() -> None:
        engine = create_async_engine("sqlite+aiosqlite://")
        async with engine.begin() as connection:
            await connection.run_sync(reg.metadata.create_all)
            await check_connection(connection)
            async with AsyncSession(connection) as session:
                await check_async_session(session)
        await engine.dispose()

    asyncio.run(main())


def test_columns() -> None:
    # the same object, so it still has rowcount
    engine = create_engine("sqlite://")
    with engine.connect() as connection:
        result = connection.execute(text("select 1 as a, 2 as b"))
        result = result.columns("b")
        assert_type(result, CursorResult)
        assert result.rowcount == -1
        assert result.all() == [(2,)]


if TYPE_CHECKING:

    async def scoped(session: async_scoped_session) -> None:
        # not run, a scope function is needed
        assert_type(await session.execute(insert(User)), CursorResult)
        assert_type(await session.execute(select(User)), "Result[User]")

    def wrong(session: Session, connection: AsyncConnection) -> None:
        session.execute(select(User)).rowcount  # E
        session.execute(update(User)).no_such_attribute  # E
        session.execute("DELETE FROM user")  # E
        session.execute()  # E
        connection.execute(delete(User)).rowcount  # E
