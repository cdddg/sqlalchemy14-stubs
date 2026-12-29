"""`sqlalchemy/sqlalchemy2-stubs#247` and
`sqlalchemy/sqlalchemy2-stubs#117`: methods of AsyncSession."""

import asyncio
from typing import Optional
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import Table
from sqlalchemy.ext.asyncio import async_object_session
from sqlalchemy.ext.asyncio import async_session
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.ext.asyncio import AsyncSessionTransaction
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


def test_objects() -> None:
    async def go() -> None:
        engine = create_async_engine("sqlite+aiosqlite://")
        async with engine.begin() as connection:
            await connection.run_sync(reg.metadata.create_all)
        async with AsyncSession(engine) as session:
            user = User()
            session.add(user)
            session.add_all([User(), User()])
            assert user in session
            assert len(session.new) == 3
            await session.flush()
            assert_type(session.is_modified(user), bool)
            assert session.is_modified(user) is False
            session.expire(user)
            session.expunge(user)
            assert user not in session
            session.expire_all()
            session.expunge_all()
        await engine.dispose()

    asyncio.run(go())


def test_transaction() -> None:
    async def go() -> None:
        engine = create_async_engine("sqlite+aiosqlite://")
        async with AsyncSession(engine) as session:
            assert_type(session.in_transaction(), bool)
            assert_type(session.in_nested_transaction(), bool)
            current = session.get_transaction()
            assert_type(current, Optional[AsyncSessionTransaction])
            assert current is None
            nested = session.get_nested_transaction()
            assert_type(nested, Optional[AsyncSessionTransaction])
            assert nested is None
        await engine.dispose()

    asyncio.run(go())


def test_lookup() -> None:
    session = AsyncSession()
    user = User()
    session.add(user)
    assert_type(async_object_session(user), Optional[AsyncSession])
    assert async_object_session(user) is session
    assert_type(async_session(session.sync_session), Optional[AsyncSession])
    assert async_session(session.sync_session) is session


if TYPE_CHECKING:

    def rejected(session: AsyncSession) -> None:
        session.add()  # E
        session.no_such_method()  # E
