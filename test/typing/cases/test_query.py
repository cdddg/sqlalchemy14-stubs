"""`sqlalchemy/sqlalchemy2-stubs#10`: type argument of Query."""

from typing import List
from typing import Optional
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import Integer
from sqlalchemy import Table
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import Query
from sqlalchemy.orm import registry
from sqlalchemy.orm import Session
from typing_extensions import assert_type

reg: registry = registry()


@reg.mapped
class User:
    __table__ = Table(
        "user", reg.metadata, Column("id", Integer, primary_key=True)
    )
    id: Mapped[int]


def users(session: Session) -> "Query[User]":
    return session.query(User)


def test_results() -> None:
    engine = create_engine("sqlite://")
    reg.metadata.create_all(engine)
    with Session(engine) as session:
        session.add(User())
        session.commit()
        query = users(session)
        assert_type(query.all(), List[User])
        assert_type(query.first(), Optional[User])
        assert_type(query.one_or_none(), Optional[User])
        assert_type(query.one(), User)
        assert_type(query.get(1), Optional[User])
        for user in query:
            assert_type(user, User)
            assert isinstance(user, User)


def test_criteria_keep_the_type() -> None:
    query = users(Session())
    assert_type(query.filter(User.id == 1), "Query[User]")
    assert_type(query.filter_by(id=1).order_by(User.id), "Query[User]")
    assert isinstance(query.filter(User.id == 1), Query)


if TYPE_CHECKING:

    def rejected(session: Session) -> None:
        text: str = users(session).one()  # E
        users(session).first().id  # E
        other: "Query[User, int]"  # E
