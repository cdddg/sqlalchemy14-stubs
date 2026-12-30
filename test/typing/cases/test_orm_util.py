"""Functions of sqlalchemy.orm: joins, with_parent(), Bundle and identity keys."""

from typing import Any
from typing import Callable
from typing import Dict
from typing import List
from typing import Optional
from typing import Sequence
from typing import Tuple
from typing import Type
from typing import TYPE_CHECKING

from sqlalchemy import Boolean
from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import ForeignKey
from sqlalchemy import inspect
from sqlalchemy import Integer
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy.orm import aliased
from sqlalchemy.orm import Bundle
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import Mapper
from sqlalchemy.orm import relationship
from sqlalchemy.orm import RelationshipProperty
from sqlalchemy.orm import Session
from sqlalchemy.orm import with_parent
from sqlalchemy.orm.collections import attribute_mapped_collection
from sqlalchemy.orm.collections import column_mapped_collection
from sqlalchemy.orm.collections import mapped_collection
from sqlalchemy.orm.util import _ORMJoin
from sqlalchemy.orm.util import AliasedClass
from sqlalchemy.orm.util import AliasedInsp
from sqlalchemy.orm.util import CascadeOptions
from sqlalchemy.orm.util import has_identity
from sqlalchemy.orm.util import identity_key
from sqlalchemy.orm.util import polymorphic_union
from sqlalchemy.orm.util import was_deleted
from sqlalchemy.orm import join as orm_join
from sqlalchemy.orm import outerjoin as orm_outerjoin
from sqlalchemy.sql import ColumnElement
from sqlalchemy.sql import Subquery
from sqlalchemy.sql.base import ColumnCollection
from typing_extensions import assert_type

Base: Any = declarative_base()


class Tag(Base):  # E[mypy]
    __tablename__ = "tag"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("user.id"))
    name = Column(String)


class User(Base):  # E[mypy]
    __tablename__ = "user"

    id = Column(Integer, primary_key=True)
    name = Column(String)
    tags: "RelationshipProperty[List[Tag]]" = relationship("Tag")
    by_name: Any = relationship(
        "Tag",
        collection_class=attribute_mapped_collection("name"),
        viewonly=True,
    )
    by_id: Any = relationship(
        "Tag", collection_class=column_mapped_collection(Tag.id), viewonly=True
    )
    by_key: Any = relationship(
        "Tag",
        collection_class=mapped_collection(lambda tag: tag.name),
        viewonly=True,
    )


class NamesBundle(Bundle):
    def create_row_processor(
        self, query: Any, procs: Any, labels: Any
    ) -> Callable[[Any], Dict[str, Any]]:
        def process(row: Any) -> Dict[str, Any]:
            return dict(zip(labels, (proc(row) for proc in procs)))

        return process


def make_session() -> Session:
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    session = Session(engine)
    session.add_all([User(id=1, name="a"), Tag(id=2, name="b", user_id=1)])
    session.commit()
    return session


def test_join() -> None:
    joined = orm_join(User, Tag, User.id == Tag.user_id)
    assert_type(joined, _ORMJoin)
    assert_type(joined.onclause, "ColumnElement[Boolean]")
    assert_type(joined.join(User, User.id == Tag.user_id), _ORMJoin)
    assert_type(joined.outerjoin(User, User.id == Tag.user_id), _ORMJoin)
    assert_type(orm_outerjoin(User, Tag, User.tags), _ORMJoin)
    session = make_session()
    assert session.query(User).select_from(joined).count() == 1
    stmt = select(User).select_from(orm_outerjoin(User, Tag, User.tags))
    assert len(session.execute(stmt).all()) == 1


def test_with_parent() -> None:
    session = make_session()
    user = session.query(User).one()
    condition = with_parent(user, User.tags)
    assert_type(condition, "ColumnElement[Boolean]")
    assert session.query(Tag).filter(condition, Tag.id > 1).count() == 1
    assert session.query(Tag).filter(with_parent(user, "tags")).count() == 1
    conditions: List["ColumnElement[Boolean]"] = [Tag.id == 2, condition]
    assert len(session.execute(select(Tag).where(*conditions)).all()) == 1


def test_bundle() -> None:
    bundle = Bundle("names", User.id, User.name)
    assert_type(bundle.name, str)
    assert_type(bundle.exprs, "List[Any]")
    assert_type(bundle.c, "ColumnCollection[Any]")
    assert_type(bundle.columns, "ColumnCollection[Any]")
    assert_type(bundle.clauses, "List[Any]")
    assert_type(bundle.entity_namespace, "ColumnCollection[Any]")
    assert_type(bundle.mapper, "Optional[Mapper]")
    assert_type(bundle.label("a"), Bundle)
    assert bundle.name == "names" and bundle.label("a").name == "a"
    assert bundle.c.keys() == ["id", "name"]
    session = make_session()
    query = session.query(bundle).filter(bundle.c.id == 1)
    assert query.order_by(bundle.c.name.desc()).one().names.name == "a"
    row = session.query(NamesBundle("x", User.id, User.name)).one()
    assert row.x == {"id": 1, "name": "a"}


def test_identity_key() -> None:
    session = make_session()
    user = session.query(User).one()
    assert_type(
        identity_key(User, 1),
        "Tuple[Type[Any], Tuple[Any, ...], Optional[Any]]",
    )
    assert_type(
        identity_key(instance=user),
        "Tuple[Type[Any], Tuple[Any, ...], Optional[Any]]",
    )
    assert_type(
        Session.identity_key(User, 1),
        "Tuple[Type[Any], Tuple[Any, ...], Optional[Any]]",
    )
    assert_type(
        session.identity_key(instance=user),
        "Tuple[Type[Any], Tuple[Any, ...], Optional[Any]]",
    )
    class_, key, token = identity_key(User, 1)
    assert class_ is User and key == (1,) and token is None
    assert session.identity_map[identity_key(instance=user)] is user


def test_state() -> None:
    session = make_session()
    user = session.query(User).one()
    assert_type(was_deleted(user), bool)
    assert_type(has_identity(user), bool)
    assert has_identity(user) and not was_deleted(user)


def test_polymorphic_union() -> None:
    tables = {"user": User.__table__, "tag": Tag.__table__}
    union = polymorphic_union(tables, "type", "all_rows")
    assert_type(union, Subquery)
    assert union.c.keys() == ["id", "name", "user_id", "type"]
    assert union.name == "all_rows"


def test_cascade_options() -> None:
    cascade = CascadeOptions("all, delete-orphan")
    assert_type(cascade.save_update, bool)
    assert_type(cascade.delete, bool)
    assert_type(cascade.refresh_expire, bool)
    assert_type(cascade.merge, bool)
    assert_type(cascade.expunge, bool)
    assert_type(cascade.delete_orphan, bool)
    assert_type(CascadeOptions.from_string("all"), CascadeOptions)
    assert cascade.delete_orphan and "delete" in cascade
    assert not CascadeOptions.from_string("all").delete_orphan


def test_collection_class() -> None:
    session = make_session()
    user = session.query(User).one()
    assert user.by_name["b"].id == 2
    assert user.by_id[2].name == "b" and list(user.by_key) == ["b"]
    assert_type(attribute_mapped_collection("name"), "Callable[[], Any]")
    assert_type(column_mapped_collection(Tag.id), "Callable[[], Any]")


def test_aliased_inspection() -> None:
    def check(inspection: AliasedInsp) -> None:
        assert_type(inspection.mapper, Mapper)
        assert_type(inspection.name, "Optional[str]")
        assert_type(inspection.class_, "Type[Any]")
        assert_type(inspection.represents_outer_join, bool)
        assert_type(inspection.with_polymorphic_mappers, "Sequence[Mapper]")
        assert inspection.name == "z" and inspection.class_ is User
        assert inspection.mapper.class_ is User

    assert_type(AliasedClass(User).__name__, str)
    # aliased() has the type of the class, so inspect() does not know the alias
    alias: Any = aliased(User, name="z")
    check(inspect(alias))


if TYPE_CHECKING:
    joined: int = orm_join(User, Tag)  # E
    orm_join(User, Tag).onclauses  # E
    parent: str = with_parent(User(), User.tags)  # E
    was_deleted(User()).foo  # E
    name: int = Bundle("a", User.id).name  # E
    Bundle("a", User.id).colums  # E
    CascadeOptions("all").delete_orphans  # E
    identity_key(User, 1).foo  # E
