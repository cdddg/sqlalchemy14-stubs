"""add_all() needs something that can be iterated."""

from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import registry
from sqlalchemy.orm import scoped_session
from sqlalchemy.orm import Session
from sqlalchemy.orm import sessionmaker

reg: registry = registry()


@reg.mapped
class User:
    __tablename__ = "user"
    id = Column(Integer, primary_key=True)


def test_add_all() -> None:
    session = Session()
    session.add_all([User(), User()])
    session.add_all((User(),))
    session.add_all(User() for _ in range(2))
    assert len(session.new) == 5
    async_session = AsyncSession()
    async_session.add_all([User(), User()])
    assert len(async_session.new) == 2
    scoped = scoped_session(sessionmaker())
    scoped.add_all({User()})
    assert len(scoped.new) == 1


if TYPE_CHECKING:
    Session().add_all(User())  # E
    Session().add_all(None)  # E
    AsyncSession().add_all(User())  # E
    scoped_session(sessionmaker()).add_all(User())  # E
