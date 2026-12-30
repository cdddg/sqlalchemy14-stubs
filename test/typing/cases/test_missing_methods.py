"""Public methods that were missing in the stubs."""

import asyncio
from typing import Any
from typing import Dict
from typing import List
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import insert
from sqlalchemy import Integer
from sqlalchemy import select
from sqlalchemy import Table
from sqlalchemy import update
from sqlalchemy.engine import Result
from sqlalchemy.ext.asyncio import async_scoped_session
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import registry
from sqlalchemy.orm import Session
from sqlalchemy.sql.dml import Insert
from sqlalchemy.sql.dml import Update
from sqlalchemy.sql.expression import Select
from sqlalchemy.sql.selectable import FromClause
from typing_extensions import assert_type

reg: registry = registry()


@reg.mapped
class User:
    __table__ = Table(
        "user", reg.metadata, Column("id", Integer, primary_key=True)
    )
    id: Mapped[int]


def test_result() -> None:
    engine = create_engine("sqlite://")
    reg.metadata.create_all(engine)
    with Session(engine) as session:
        session.add_all([User(), User()])
        session.flush()
        result = session.execute(select(User))
        assert_type(result.closed, bool)
        closed = result.closed
        assert not closed
        result.close()
        assert result.closed

        scalars = session.scalars(select(User)).yield_per(1)
        assert isinstance(scalars.first(), User)
        assert_type(scalars.closed, bool)
        scalars.close()
        assert scalars.closed

        mappings = session.execute(select(User)).mappings().yield_per(1)
        assert len(mappings.all()) == 2
        mappings.close()
        assert mappings.closed


def test_add_cte() -> None:
    cte = select(User).cte("other")
    # the ORM does not render it for a SELECT of a mapped class
    assert_type(select(User).add_cte(cte), Select[User])
    assert "WITH other AS" in str(select(User.__table__).add_cte(cte))
    inserted = insert(User).add_cte(cte)
    assert_type(inserted, Insert)
    assert "WITH other AS" in str(inserted)
    updated = update(User).add_cte(cte)
    assert_type(updated, Update)
    assert "WITH other AS" in str(updated)


def test_inspect_statement() -> None:
    froms = select(User).columns_clause_froms
    assert_type(froms, List[FromClause])
    assert [str(x) for x in froms] == ["user"]
    statement = insert(User).returning(User.id)
    entity = statement.entity_description
    assert_type(entity, Dict[str, Any])
    assert entity["entity"] is User
    columns = statement.returning_column_descriptions
    assert_type(columns, List[Dict[str, Any]])
    assert columns[0]["name"] == "id"


def test_async_session() -> None:
    async def go() -> None:
        engine = create_async_engine("sqlite+aiosqlite://")
        async with engine.begin() as connection:
            await connection.run_sync(reg.metadata.create_all)

        def factory() -> AsyncSession:
            return AsyncSession(engine)

        scoped = async_scoped_session(factory, lambda: 1)
        scoped.add(User())
        await scoped.flush()
        result = await scoped.stream(select(User))
        async for user in result.scalars():
            assert_type(user, User)
            assert isinstance(user, User)
        await result.close()
        await scoped.rollback()
        await scoped.invalidate()
        await scoped.remove()

        session = AsyncSession(engine)
        await session.connection()
        await session.invalidate()
        await engine.dispose()

    asyncio.run(go())


if TYPE_CHECKING:

    def wrong(result: "Result[User]", session: AsyncSession) -> None:
        select(User).add_cte("no")  # E
        result.scalars().yield_per("no")  # E
        result.closed()  # E
        session.invalidate(1)  # E
        result.no_such_method()  # E
