"""The history of an attribute, a scoped session and a dynamic relationship."""

from typing import Any
from typing import List
from typing import Optional
from typing import Tuple
from typing import TYPE_CHECKING
from typing import Union

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import ForeignKey
from sqlalchemy import Integer
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy import Table
from sqlalchemy.engine import Engine
from sqlalchemy.orm import AppenderQuery
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import registry
from sqlalchemy.orm import relationship
from sqlalchemy.orm import RelationshipProperty
from sqlalchemy.orm import scoped_session
from sqlalchemy.orm import Session
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm.attributes import del_attribute
from sqlalchemy.orm.attributes import flag_modified
from sqlalchemy.orm.attributes import get_attribute
from sqlalchemy.orm.attributes import get_history
from sqlalchemy.orm.attributes import History
from sqlalchemy.orm.attributes import set_attribute
from sqlalchemy.orm.attributes import set_committed_value
from sqlalchemy.pool import StaticPool
from typing_extensions import assert_type

reg: registry = registry()


@reg.mapped
class User:
    __table__ = Table(
        "user",
        reg.metadata,
        Column("id", Integer, primary_key=True),
        Column("name", String(10)),
        Column("parent_id", ForeignKey("user.id")),
    )
    id: Mapped[int]
    name: Mapped[Optional[str]]
    parent_id: Mapped[Optional[int]]
    children: "RelationshipProperty[AppenderQuery]" = relationship(
        "User", lazy="dynamic"
    )


def new_engine() -> Engine:
    engine = create_engine("sqlite://", poolclass=StaticPool)
    reg.metadata.create_all(engine)
    return engine


def test_history() -> None:
    user = User()
    user.name = "a"
    history = get_history(user, "name")
    assert_type(history, History)
    assert_type(bool(history), bool)
    assert_type(history.empty(), bool)
    assert_type(history.sum(), "List[Any]")
    assert_type(history.non_added(), "List[Any]")
    assert_type(history.non_deleted(), "List[Any]")
    assert_type(history.has_changes(), bool)
    assert_type(history.added, "Union[Tuple[Any, ...], List[Any]]")
    assert history.has_changes() and not history.empty()
    assert history.non_deleted() == ["a"]
    set_attribute(user, "name", "b")
    assert get_attribute(user, "name") == "b"
    del_attribute(user, "name")
    set_committed_value(user, "name", "c")
    flag_modified(user, "name")
    assert user.name == "c"


def test_dynamic_relationship() -> None:
    with Session(new_engine()) as session:
        user = User()
        session.add(user)
        session.flush()
        # with the plugin user.children is Any
        children: AppenderQuery = getattr(user, "children")
        children.append(User())
        children.extend([User()])
        session.flush()
        assert_type(children.filter(User.id > 1), AppenderQuery)
        assert_type(children.where(User.id > 1), AppenderQuery)
        assert_type(children.filter_by(id=2), AppenderQuery)
        assert_type(children.order_by(User.id), AppenderQuery)
        assert_type(children.limit(1), AppenderQuery)
        assert_type(children.offset(1), AppenderQuery)
        assert_type(children.slice(0, 1), AppenderQuery)
        assert_type(children.count(), int)
        assert_type(children.all(), "List[Any]")
        assert children.count() == 2
        assert len(children.filter(User.id > 2).all()) == 1
        children.remove(children.order_by(User.id).all()[0])
        session.flush()
        assert children.count() == 1


def test_scoped_session() -> None:
    engine = new_engine()
    scoped = scoped_session(sessionmaker(engine))
    assert_type(scoped(), Session)
    session = scoped()
    assert scoped() is session
    scoped.add(User())
    scoped.commit()
    assert_type(scoped.query(User).count(), int)
    assert scoped.query(User).count() == 1
    assert scoped.execute(select(User)).scalars().one().id == 1
    scoped.remove()
    assert scoped() is not session
    scoped.remove()


if TYPE_CHECKING:
    get_history(User(), "name").has_changes().id  # E
