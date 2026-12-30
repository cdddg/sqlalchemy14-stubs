"""scoped_session() and async_scoped_session() return the class of the factory."""

import asyncio
from typing import Any
from typing import Callable
from typing import cast
from typing import TYPE_CHECKING

from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import async_scoped_session
from sqlalchemy.ext.asyncio import AsyncEngine
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.orm import scoped_session
from sqlalchemy.orm import Session
from sqlalchemy.orm import sessionmaker
from typing_extensions import assert_type


class MySession(Session):
    def tenant(self) -> str:
        return "a"


class MyAsyncSession(AsyncSession):
    def tenant(self) -> str:
        return "a"


class Repository:
    def __init__(self, session: MySession) -> None:
        self.session = session


class AsyncRepository:
    def __init__(self, session: MyAsyncSession) -> None:
        self.session = session


def new_session() -> MySession:
    return MySession(create_engine("sqlite://"))


def new_async_scoped_session(
    engine: AsyncEngine,
) -> "async_scoped_session[MyAsyncSession]":
    factory = sessionmaker(engine, class_=MyAsyncSession)
    return async_scoped_session(factory, scopefunc=asyncio.current_task)


def test_class() -> None:
    engine = create_engine("sqlite://")
    scoped = scoped_session(sessionmaker(engine, class_=MySession))
    assert_type(scoped(), MySession)
    assert_type(scoped().tenant(), str)
    assert scoped().tenant() == "a"
    assert Repository(scoped()).session is scoped()
    assert_type(scoped.session_factory(), MySession)
    # the methods of a session are still there
    assert scoped.bind is engine
    scoped.remove()


def test_function() -> None:
    scoped = scoped_session(new_session, scopefunc=lambda: 1)
    assert_type(scoped(), MySession)
    assert scoped().tenant() == "a"


def test_default() -> None:
    scoped = scoped_session(sessionmaker(create_engine("sqlite://")))
    assert_type(scoped(), Session)
    assert not isinstance(scoped(), MySession)

    # no type argument is needed, also with "strict"
    def check(session: scoped_session) -> None:
        assert_type(session(), Session)

    check(scoped)


def test_any() -> None:
    factory = cast("Callable[..., Any]", new_session)
    assert scoped_session(factory)().tenant() == "a"


def test_async() -> None:
    async def go() -> None:
        engine = create_async_engine("sqlite+aiosqlite://")
        scoped = new_async_scoped_session(engine)
        assert_type(scoped(), MyAsyncSession)
        assert_type(scoped().tenant(), str)
        assert scoped().tenant() == "a"
        assert AsyncRepository(scoped()).session is scoped()
        async with scoped() as session:
            assert_type(session, MyAsyncSession)
            assert session.tenant() == "a"
        assert_type(scoped.session_factory(), MyAsyncSession)
        await scoped.remove()

        # the class comes from the factory, also without an annotation
        custom = async_scoped_session(
            sessionmaker(engine, class_=MyAsyncSession),
            scopefunc=asyncio.current_task,
        )
        assert_type(custom(), MyAsyncSession)
        assert custom().tenant() == "a"

        default = async_scoped_session(
            sessionmaker(engine, class_=AsyncSession),
            scopefunc=asyncio.current_task,
        )
        assert_type(default(), AsyncSession)
        assert not isinstance(default(), MyAsyncSession)

        def check(session: async_scoped_session) -> None:
            assert_type(session(), AsyncSession)

        check(default)
        await engine.dispose()

    asyncio.run(go())


if TYPE_CHECKING:
    plain = scoped_session(sessionmaker())
    plain().tenant()  # E
    Repository(plain())  # E
    scoped_session(new_session)().tenants()  # E
    scoped_session(dict)  # E
    async_plain = async_scoped_session(
        sessionmaker(class_=AsyncSession), scopefunc=asyncio.current_task
    )
    async_plain().tenant()  # E
    AsyncRepository(async_plain())  # E
    wrong: "async_scoped_session[Session]"  # E
