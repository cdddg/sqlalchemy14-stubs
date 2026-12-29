"""execute() and the other methods accept lambda_stmt()."""

import asyncio
from typing import Any
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import insert
from sqlalchemy import Integer
from sqlalchemy import lambda_stmt
from sqlalchemy import select
from sqlalchemy.engine import Result
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.orm import load_only
from sqlalchemy.orm import registry
from sqlalchemy.orm import scoped_session
from sqlalchemy.orm import Session
from sqlalchemy.orm import sessionmaker
from sqlalchemy.sql import Executable
from sqlalchemy.sql import Select
from sqlalchemy.sql.lambdas import StatementLambdaElement

reg: registry = registry()


@reg.mapped
class User:
    __tablename__ = "user"
    id = Column(Integer, primary_key=True)


def by_id(number: int) -> StatementLambdaElement:
    stmt = lambda_stmt(lambda: select(User.id))
    stmt += lambda query: query.where(User.id == number)
    return stmt


def test_session() -> None:
    engine = create_engine("sqlite://")
    reg.metadata.create_all(engine)
    with Session(engine) as session:
        session.execute(lambda_stmt(lambda: insert(User)), {"id": 1})
        result: Result = session.execute(by_id(1))
        assert result.scalar_one() == 1
        assert session.scalar(by_id(1)) == 1
        assert session.scalars(by_id(2)).all() == []
        # without the cache
        stmt = lambda_stmt(lambda: select(User.id)).spoil()
        assert session.execute(stmt).scalar_one() == 1
        stmt = stmt + (lambda query: query.where(User.id == 2))
        assert session.execute(stmt).first() is None
        session.commit()
    scoped = scoped_session(sessionmaker(engine))
    assert scoped.execute(by_id(1)).scalar_one() == 1
    scoped.remove()
    with engine.connect() as connection:
        assert connection.execute(by_id(1)).scalar_one() == 1


def test_asyncio() -> None:
    async def go() -> None:
        engine = create_async_engine("sqlite+aiosqlite://")
        async with engine.begin() as connection:
            await connection.run_sync(reg.metadata.create_all)
            await connection.execute(insert(User), {"id": 1})
            assert (await connection.execute(by_id(1))).scalar_one() == 1
            assert await connection.scalar(by_id(1)) == 1
            async with AsyncSession(connection) as session:
                assert (await session.execute(by_id(1))).scalar_one() == 1
                assert await session.scalar(by_id(1)) == 1
                assert (await session.scalars(by_id(1))).all() == [1]
                result = await session.stream(by_id(1))
                assert await result.scalars().all() == [1]
                scalars = await session.stream_scalars(by_id(1))
                assert await scalars.all() == [1]
        await engine.dispose()

    asyncio.run(go())


def test_options() -> None:
    # these return the statement in the lambda
    plain: Select = by_id(1).execution_options(yield_per=10)
    assert isinstance(plain, Select)
    plain = by_id(1).options(load_only(User.id))
    assert isinstance(plain, Select)
    plain = lambda_stmt(lambda: select(User.id)).spoil().options()
    assert isinstance(plain, Select)


class LoggedSession(Session):
    # a subclass does not have to know lambda_stmt()
    def execute(self, statement: Executable, *args: Any, **kw: Any) -> Any:
        return super().execute(statement, *args, **kw)


def test_subclass() -> None:
    engine = create_engine("sqlite://")
    reg.metadata.create_all(engine)
    with LoggedSession(engine) as session:
        assert session.execute(by_id(1)).first() is None


if TYPE_CHECKING:
    Session().execute(by_id)  # E
    Session().execute(User)  # E
