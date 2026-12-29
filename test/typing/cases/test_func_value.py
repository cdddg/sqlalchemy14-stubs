"""select() with a function whose value is known."""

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
from sqlalchemy.orm import registry
from sqlalchemy.orm import Session
from typing_extensions import assert_type

reg: registry = registry()

# not attributes of a class, so the mypy plugin does not change them
number = Column("id", Integer, primary_key=True)
name = Column("name", String)


@reg.mapped
class Item:
    __tablename__ = "item"
    id = Column(Integer, primary_key=True)
    name = Column(String)


def new_session(rows: int) -> Session:
    engine = create_engine("sqlite://")
    reg.metadata.create_all(engine)
    session = Session(engine)
    for _ in range(rows):
        session.add(Item())
    session.flush()
    return session


def test_count() -> None:
    with new_session(rows=2) as session:
        count = session.execute(select(func.count(Item.id))).scalar_one()
        assert_type(count, int)
        assert count + 1 == 3
        stmt = select(func.count()).select_from(Item)
        assert_type(session.scalar(stmt), Optional[int])
        assert session.scalar(stmt) == 2
    with new_session(rows=0) as session:
        assert session.execute(select(func.count(Item.id))).scalar_one() == 0


def test_no_rows() -> None:
    with new_session(rows=0) as session:
        for function in (func.max(number), func.min(number), func.sum(number)):
            stmt = select(function).select_from(Item)
            assert session.execute(stmt).scalar_one() is None
        largest = session.execute(
            select(func.max(number)).select_from(Item)
        ).scalar_one()
        assert_type(largest, Optional[int])
        smallest = session.execute(
            select(func.min(name)).select_from(Item)
        ).scalar_one()
        assert_type(smallest, Optional[str])
        total = session.execute(
            select(func.sum(number)).select_from(Item)
        ).scalar_one()
        assert_type(total, Optional[int])


def test_rows() -> None:
    with new_session(rows=2) as session:
        stmt = select(func.max(number)).select_from(Item).group_by(Item.id)
        assert_type(session.scalars(stmt).all(), List[Optional[int]])
        assert session.scalars(stmt).all() == [1, 2]


def test_coalesce() -> None:
    with new_session(rows=0) as session:
        first = select(func.coalesce(number, 0)).select_from(Item)
        assert_type(session.scalars(first).all(), List[int])
        total = select(func.coalesce(func.sum(Item.id), 0))
        value: int = session.execute(total).scalar_one()
        assert value == 0


def test_other_functions() -> None:
    with new_session(rows=0) as session:
        lower = session.execute(select(func.lower("A"))).scalar_one()
        assert_type(lower, Any)
        assert lower == "a"


if TYPE_CHECKING:
    session = new_session(rows=0)
    session.execute(select(func.max(number))).scalar_one() + 1  # E
    text: str = session.execute(select(func.count())).scalar_one()  # E
    session.execute(select(func.count())).scalar_one().no_such_method()  # E
