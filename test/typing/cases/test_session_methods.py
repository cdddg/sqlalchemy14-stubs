"""Every method of a Session."""

from typing import Any
from typing import List
from typing import MutableMapping
from typing import Optional
from typing import TYPE_CHECKING
from typing import Union

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import event
from sqlalchemy import insert
from sqlalchemy import Integer
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy import Table
from sqlalchemy.engine import Connection
from sqlalchemy.engine import CursorResult
from sqlalchemy.engine import Engine
from sqlalchemy.engine import ScalarResult
from sqlalchemy.orm import close_all_sessions
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import Mapper
from sqlalchemy.orm import object_session
from sqlalchemy.orm import ORMExecuteState
from sqlalchemy.orm import registry
from sqlalchemy.orm import Session
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import SessionTransaction
from sqlalchemy.orm.identity import WeakInstanceDict
from sqlalchemy.pool import StaticPool
from sqlalchemy.util import IdentitySet
from typing_extensions import assert_type

reg: registry = registry()


@reg.mapped
class User:
    __table__ = Table(
        "user",
        reg.metadata,
        Column("id", Integer, primary_key=True),
        Column("name", String(10)),
    )
    id: Mapped[int]
    name: Mapped[Optional[str]]


def new_engine() -> Engine:
    engine = create_engine("sqlite://", poolclass=StaticPool)
    reg.metadata.create_all(engine)
    return engine


def test_objects() -> None:
    session = Session(new_engine(), future=True)
    user, other = User(), User()
    session.add_all([user, other])
    assert_type(user in session, bool)
    assert_type(session.new, "IdentitySet[Any]")
    assert_type(session.dirty, "IdentitySet[Any]")
    assert_type(session.deleted, "IdentitySet[Any]")
    assert_type(session.is_modified(user), bool)
    assert_type(session.identity_map, WeakInstanceDict)
    assert_type(session.info, "MutableMapping[Any, Any]")
    assert_type(list(session), "List[Any]")
    assert user in session and len(session.new) == 2
    session.flush()
    user.name = "a"
    assert session.is_modified(user) and list(session.dirty) == [user]
    session.delete(other)
    assert list(session.deleted) == [other]
    session.commit()
    assert_type(session.get(User, 1), "Optional[User]")
    assert_type(session.merge(user), User)
    assert_type(object_session(user), "Optional[Session]")
    assert object_session(user) is session
    assert session.get(User, 1) is user
    session.expire(user, ["name"])
    session.refresh(user, ["name"])
    assert user.name == "a"
    session.expunge(user)
    assert user not in session
    session.info["a"] = 1
    session.expunge_all()
    session.expire_all()
    session.close()


def test_execute() -> None:
    session = Session(new_engine())
    stmt = insert(User)
    assert_type(
        session.execute(stmt, [{"name": "a"}, {"name": "b"}]), CursorResult
    )
    assert_type(session.scalar(select(User)), "Optional[User]")
    assert_type(session.scalars(select(User)), "ScalarResult[User]")
    assert_type(session.connection(), Connection)
    assert_type(session.get_bind(), "Union[Connection, Engine]")
    assert_type(session.bind, "Optional[Union[Connection, Engine]]")
    with session.no_autoflush as same:
        assert_type(same, Session)
        assert same is session
    assert len(session.scalars(select(User)).all()) == 2


def test_transaction() -> None:
    session = Session(new_engine(), future=True)
    assert_type(session.in_transaction(), bool)
    assert_type(session.in_nested_transaction(), bool)
    assert_type(session.get_transaction(), "Optional[SessionTransaction]")
    assert_type(
        session.get_nested_transaction(), "Optional[SessionTransaction]"
    )
    assert_type(session.is_active, bool)
    assert session.get_transaction() is None
    transaction = session.begin()
    assert_type(transaction, SessionTransaction)
    assert_type(transaction.is_active, bool)
    assert_type(transaction.nested, bool)
    assert session.in_transaction()
    with session.begin_nested() as nested:
        assert_type(nested, SessionTransaction)
        assert_type(nested.parent, "Optional[SessionTransaction]")
        assert nested.nested and session.in_nested_transaction()
        session.add(User())
    transaction.commit()
    with session.begin():
        assert session.query(User).count() == 1
    session.rollback()


def test_maker() -> None:
    maker = sessionmaker(new_engine())
    assert_type(maker, "sessionmaker[Session]")
    with maker.begin() as session:
        assert_type(session, Session)
        assert isinstance(session, Session)
        session.add(User())
    with maker() as session:
        assert session.query(User).count() == 1
    maker.configure(autoflush=False)
    session = maker(expire_on_commit=False)
    assert_type(session, Session)
    assert not session.autoflush
    close_all_sessions()


def test_execute_event() -> None:
    session = Session(new_engine())
    statements: List[bool] = []

    def listener(state: ORMExecuteState) -> None:
        assert_type(state.is_select, bool)
        assert_type(state.is_insert, bool)
        assert_type(state.is_update, bool)
        assert_type(state.is_delete, bool)
        assert_type(state.is_orm_statement, bool)
        assert_type(state.is_column_load, bool)
        assert_type(state.is_relationship_load, bool)
        assert_type(state.bind_mapper, "Optional[Mapper]")
        assert_type(state.all_mappers, "List[Mapper]")
        assert_type(state.session, Session)
        assert_type(state.invoke_statement(), Any)
        statements.append(state.is_select)

    event.listen(session, "do_orm_execute", listener)
    session.execute(select(User))
    assert statements == [True]


if TYPE_CHECKING:
    session = Session()
    session.get(User, 1).id  # E
    session.is_active()  # E
    session.get_transaction().commit()  # E
    session.is_modified(User()).id  # E
