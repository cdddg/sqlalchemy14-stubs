"""The result of select() has the type of the first column."""

import asyncio
from typing import Any
from typing import List
from typing import Optional
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import func
from sqlalchemy import Integer
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy import text
from sqlalchemy.engine import Result
from sqlalchemy.engine import Row
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.future import select as future_select
from sqlalchemy.orm import aliased
from sqlalchemy.orm import registry
from sqlalchemy.orm import scoped_session
from sqlalchemy.orm import Session
from sqlalchemy.orm import sessionmaker
from sqlalchemy.sql.expression import Select
from typing_extensions import assert_type

reg: registry = registry()


@reg.mapped
class User:
    __tablename__ = "user"
    id = Column(Integer, primary_key=True)
    name = Column(String)

    @hybrid_property
    def next_id(self) -> int:
        return self.id + 1  # E[mypy-plugin]


@reg.mapped
class Group:
    __tablename__ = "group"
    id = Column(Integer, primary_key=True)


def new_user() -> User:
    user = User()
    user.id, user.name = 1, "a"
    return user


def new_session() -> Session:
    engine = create_engine("sqlite://")
    reg.metadata.create_all(engine)
    session = Session(engine)
    session.add(new_user())
    session.flush()
    return session


def test_class() -> None:
    with new_session() as session:
        stmt = select(User)
        users = session.execute(stmt).scalars().all()
        assert_type(users, List[User])
        assert [user.id for user in users] == [1]
        assert_type(session.execute(stmt).scalar_one(), User)
        assert_type(session.execute(stmt).scalar_one_or_none(), Optional[User])
        assert_type(session.execute(stmt).scalar(), Optional[User])
        assert_type(session.execute(stmt).scalars().one(), User)
        assert_type(session.execute(stmt).scalars().first(), Optional[User])
        assert_type(session.execute(stmt).unique().scalars().one(), User)
        user = session.scalar(stmt)
        assert_type(user, Optional[User])
        assert user is not None
        for user in session.scalars(stmt):
            assert isinstance(user, User)
            assert_type(user, User)


def test_methods_of_select() -> None:
    stmt = (
        select(User)
        .filter_by(name="a")
        .join(Group, Group.id == User.id, isouter=True)
        .where(User.id == 1)
        .order_by(User.name.desc())
        .distinct()
        .limit(1)
        .execution_options(populate_existing=True)
    )
    with new_session() as session:
        assert_type(session.execute(stmt).scalars().one(), User)


def test_columns() -> None:
    with new_session() as session:
        ids = session.execute(select(User.id)).scalars().all()
        # the plugin does not look at primary_key and nullable
        assert_type(ids, List[int])  # E[mypy-plugin]
        assert ids == [1]
        # not an attribute of a class, so the plugin does not change it
        column = Column("name", String)
        names = session.scalars(select(column).select_from(User)).all()
        assert_type(names, List[Optional[str]])
        assert names == ["a"]


def test_hybrid() -> None:
    with new_session() as session:
        ids = session.scalars(select(User.next_id)).all()
        # Any with Pyrefly, because Mapped has a base class that is Any
        assert_type(ids, List[int])  # E[pyrefly]
        assert ids == [2]


def test_first_of_several_columns() -> None:
    stmt = select(User, Group.id).join(Group, isouter=True, onclause=text("1"))
    with new_session() as session:
        assert_type(session.execute(stmt).scalars().all(), List[User])
        assert isinstance(session.execute(stmt).scalars().one(), User)
        rows = session.execute(stmt).all()
        assert_type(rows, List[Row])
        assert_type(session.execute(stmt).scalars(1).all(), List[Any])
        assert session.execute(stmt).scalars(1).all() == [None]
        by_name = session.execute(stmt).columns("id").scalars().all()
        assert_type(by_name, List[Any])
        assert by_name == [None]


def test_other_columns() -> None:
    changed = select(User).with_only_columns(User.name, User.id)
    with new_session() as session:
        assert_type(session.execute(changed).scalars().all(), List[Any])
        assert session.execute(changed).scalars().all() == ["a"]
        label = select(User.name.label("x"))
        assert_type(session.scalars(label).all(), List[Any])
        count = session.execute(select(func.count())).scalar_one()
        assert count + 1 == 2
        assert_type(session.scalars(text("select 1")).all(), List[Any])
        assert_type(session.scalar(text("select 1")), Any)


def test_aliased() -> None:
    other = aliased(User)
    with new_session() as session:
        assert_type(session.scalars(select(other)).one(), User)


def test_other_select_and_session() -> None:
    engine = create_engine("sqlite://")
    reg.metadata.create_all(engine)
    session = scoped_session(sessionmaker(engine))
    session.add(new_user())
    user = session.execute(future_select(User)).scalars().one()
    assert_type(user, User)
    assert_type(session.scalar(future_select(User)), Optional[User])
    session.remove()


def test_async_session() -> None:
    async def run() -> None:
        engine = create_async_engine("sqlite+aiosqlite://")
        async with engine.begin() as connection:
            await connection.run_sync(reg.metadata.create_all)
        async with AsyncSession(engine) as session:
            session.add(new_user())
            await session.flush()
            stmt = select(User).where(User.id == 1)
            result = await session.execute(stmt)
            assert_type(result.scalars().all(), List[User])
            assert_type(await session.scalar(stmt), Optional[User])
            assert_type((await session.scalars(stmt)).one(), User)
            stream = await session.stream(stmt)
            assert_type(await stream.scalars().one(), User)
            scalars = await session.stream_scalars(stmt)
            async for user in scalars:
                assert isinstance(user, User)
                assert_type(user, User)
        await engine.dispose()

    asyncio.run(run())


def test_annotation_without_type_argument() -> None:
    def execute(session: Session, stmt: Select) -> Result:
        return session.execute(stmt)

    with new_session() as session:
        result = execute(session, select(User))
        assert_type(result.scalars().all(), List[Any])
        assert len(execute(session, select(User)).all()) == 1


if TYPE_CHECKING:
    session = new_session()
    session.execute(select(User)).scalars().one().no_such_column  # E
    session.scalars(select(User)).all()[0].no_such_column  # E
    session.scalar(select(User)).name  # E
    group: Group = session.execute(select(User)).scalar_one()  # E
    number: int = session.scalars(select(User)).one().id  # E[mypy-plugin]
    name: str = session.scalars(select(Column("name", String))).one()  # E
    session.execute(User)  # E
