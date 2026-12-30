"""The options of a query that load attributes."""

from typing import List
from typing import Optional
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import ForeignKey
from sqlalchemy import insert
from sqlalchemy import inspect
from sqlalchemy import Integer
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy import Table
from sqlalchemy.orm import contains_eager
from sqlalchemy.orm import defaultload
from sqlalchemy.orm import defer
from sqlalchemy.orm import immediateload
from sqlalchemy.orm import joinedload
from sqlalchemy.orm import lazyload
from sqlalchemy.orm import Load
from sqlalchemy.orm import load_only
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import noload
from sqlalchemy.orm import raiseload
from sqlalchemy.orm import registry
from sqlalchemy.orm import relationship
from sqlalchemy.orm import RelationshipProperty
from sqlalchemy.orm import selectinload
from sqlalchemy.orm import Session
from sqlalchemy.orm import subqueryload
from sqlalchemy.orm import undefer
from sqlalchemy.orm import undefer_group
from sqlalchemy.orm import with_parent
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
    children: "RelationshipProperty[List[User]]" = relationship("User")


def new_session() -> Session:
    engine = create_engine("sqlite://", poolclass=StaticPool)
    reg.metadata.create_all(engine)
    session = Session(engine)
    session.execute(insert(User), [{"id": 1, "name": "a"}])
    session.execute(insert(User), [{"id": 2, "name": "b", "parent_id": 1}])
    return session


def test_functions() -> None:
    assert_type(joinedload(User.children, innerjoin=True), Load)
    assert_type(subqueryload(User.children), Load)
    assert_type(selectinload(User.children), Load)
    assert_type(lazyload(User.children), Load)
    assert_type(immediateload(User.children), Load)
    assert_type(noload(User.children), Load)
    assert_type(raiseload(User.children, sql_only=True), Load)
    assert_type(defaultload(User.children), Load)
    assert_type(contains_eager(User.children), Load)
    assert_type(load_only(User.id, User.name), Load)
    assert_type(defer(User.name, raiseload=True), Load)
    assert_type(undefer(User.name), Load)
    assert_type(undefer_group("a"), Load)
    assert_type(joinedload(User.children).joinedload(User.children), Load)
    assert_type(joinedload(User.children).load_only(User.id), Load)
    assert_type(defaultload(User.children).defer(User.name), Load)


def test_load() -> None:
    load = Load(User)
    assert_type(load, Load)
    assert_type(load.joinedload(User.children), Load)
    assert_type(load.subqueryload(User.children), Load)
    assert_type(load.selectinload(User.children), Load)
    assert_type(load.lazyload(User.children), Load)
    assert_type(load.immediateload(User.children), Load)
    assert_type(load.noload(User.children), Load)
    assert_type(load.raiseload(User.children), Load)
    assert_type(load.defaultload(User.children), Load)
    assert_type(load.contains_eager(User.children), Load)
    assert_type(load.load_only(User.id), Load)
    assert_type(load.defer(User.name), Load)
    assert_type(load.undefer(User.name), Load)
    assert_type(load.undefer_group("a"), Load)


def test_list() -> None:
    def with_default(options: List[Load]) -> List[Load]:
        result = [load_only(User.name)]
        result.extend(options)
        result.append(Load(User).selectinload(User.children))
        return result

    options = with_default([joinedload(User.children)])
    assert len(options) == 3
    assert all(isinstance(option, Load) for option in options)


def test_result() -> None:
    options = [
        joinedload(User.children),
        subqueryload(User.children),
        selectinload(User.children),
        immediateload(User.children),
        Load(User).selectinload(User.children),
        selectinload(User.children).load_only(User.id),
    ]
    for option in options:
        with new_session() as session:
            stmt = select(User).where(User.id == 1).options(option)
            user = session.execute(stmt).unique().scalars().one()
            assert "children" not in inspect(user).unloaded
    with new_session() as session:
        user = (
            session.query(User)
            .options(defer(User.name))
            .where(User.id == 1)
            .one()
        )
        assert "name" in inspect(user).unloaded


def test_with_parent() -> None:
    with new_session() as session:
        user = session.get(User, 1)
        assert user is not None
        child = (
            session.query(User).where(with_parent(user, User.children)).one()
        )
        assert child.name == "b"
        child = session.query(User).with_parent(user, User.children).one()
        assert child.name == "b"


if TYPE_CHECKING:
    joinedload()  # E
    joinedload(User.children).nothing()  # E
    Load(User).nothing()  # E
