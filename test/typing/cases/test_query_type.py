"""The type of session.query()."""

from typing import Any
from typing import List
from typing import Optional
from typing import Type
from typing import TYPE_CHECKING
from typing import TypeVar

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import func
from sqlalchemy import Integer
from sqlalchemy import MetaData
from sqlalchemy import String
from sqlalchemy import Table
from sqlalchemy.engine import Row
from sqlalchemy.orm import aliased
from sqlalchemy.orm import Bundle
from sqlalchemy.orm import Query
from sqlalchemy.orm import registry
from sqlalchemy.orm import scoped_session
from sqlalchemy.orm import Session
from sqlalchemy.orm import sessionmaker
from typing_extensions import assert_type

_T = TypeVar("_T")

reg: registry = registry()


@reg.mapped
class User:
    __tablename__ = "user"
    id = Column(Integer, primary_key=True)
    name = Column(String)


def new_session() -> Session:
    engine = create_engine("sqlite://")
    reg.metadata.create_all(engine)
    session = Session(engine)
    user = User()
    user.name = "a"
    session.add(user)
    session.flush()
    return session


def find(session: Session, class_: Type[_T]) -> List[_T]:
    return session.query(class_).all()


def test_class() -> None:
    with new_session() as session:
        query = session.query(User)
        assert_type(query, "Query[User]")
        assert_type(query.all(), List[User])
        assert_type(query.one(), User)
        filtered = query.filter(User.name == "a").order_by(User.id)
        assert_type(filtered.first(), Optional[User])
        assert isinstance(filtered.first(), User)
        assert_type(query.get(1), Optional[User])
        assert query.get(2) is None
        for user in query:
            assert_type(user, User)
        assert_type(query[0], User)
        assert isinstance(query[0], User)
        assert_type(query[0:1], List[User])
        assert len(query[0:1]) == 1
        assert_type(query.union(query).from_self().one(), User)
        assert isinstance(query.union(query).from_self().one(), User)


def test_alias_and_type_variable() -> None:
    with new_session() as session:
        assert_type(session.query(aliased(User)).one(), User)
        assert isinstance(session.query(aliased(User)).one(), User)
        assert_type(find(session, User), List[User])
        assert len(find(session, User)) == 1


def test_scoped_session() -> None:
    scoped = scoped_session(sessionmaker(create_engine("sqlite://")))
    assert_type(scoped.query(User), "Query[User]")
    assert_type(scoped().query(User), "Query[User]")
    assert "FROM user" in str(scoped.query(User)).replace('"', "")


def test_rows() -> None:
    # the columns of a Row are not known
    with new_session() as session:
        assert_type(session.query(User.id), "Query[Any]")
        assert_type(session.query(User, User.id), "Query[Any]")
        assert_type(session.query(func.count(User.id)), "Query[Any]")
        assert_type(session.query(Bundle("b", User.id)), "Query[Any]")
        table = Table("other", MetaData(), Column("id", Integer))
        assert_type(session.query(table), "Query[Any]")
        assert isinstance(session.query(User.id).one(), Row)
        assert isinstance(session.query(User, User.id).one(), Row)
        assert session.query(User.id).scalar() == 1


def test_other_entities() -> None:
    # These change the type of the result.  It is not Query[Any], because a
    # subclass of Query has other methods.
    with new_session() as session:
        query = session.query(User)
        assert_type(query.with_entities(User.id), Any)
        assert isinstance(query.with_entities(User.id).one(), Row)
        users = session.query(User.id).with_entities(User)
        assert isinstance(users.one(), User)
        assert_type(query.add_columns(User.id), Any)
        assert isinstance(query.add_columns(User.id).one(), Row)
        assert_type(query.add_column(User.id), Any)
        assert_type(query.add_entity(User), Any)
        assert isinstance(query.add_entity(User).one(), Row)
        assert_type(query.from_self(User.id), Any)
        assert isinstance(query.from_self(User.id).one(), Row)


if TYPE_CHECKING:
    _Query = Query[Any]
else:
    _Query = Query


class PageQuery(_Query):
    def page(self, size: int) -> List[Any]:
        return self.limit(size).all()


def test_subclass() -> None:
    with new_session() as session:
        query = PageQuery([User], session)
        assert len(query.filter(User.id == 1).page(5)) == 1
        assert len(query.with_entities(User.id).page(5)) == 1
        assert len(query.with_entities(User).page(5)) == 1
        assert len(query.add_columns(User.id).page(5)) == 1
        assert len(query.add_column(User.id).page(5)) == 1
        assert len(query.add_entity(User).page(5)) == 1
        assert len(query.from_self(User.id).page(5)) == 1
        query = query.with_entities(User.id)
        assert isinstance(query, PageQuery)


if TYPE_CHECKING:
    session = new_session()
    session.query(User).one().no_such_name  # E
    names: List[str] = session.query(User).all()  # E
    session.query(User).first().name  # E
    session.query(User)["a"]  # E
    unknown: Any = session.query(User.id).one().id
