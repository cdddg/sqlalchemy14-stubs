"""The attributes of mapped properties, foreign(), remote() and association_proxy()."""

from typing import Any
from typing import Callable
from typing import Dict
from typing import List
from typing import NoReturn
from typing import Optional
from typing import Set
from typing import Tuple
from typing import Type
from typing import TYPE_CHECKING

from sqlalchemy import Boolean
from sqlalchemy import Column
from sqlalchemy import ForeignKey
from sqlalchemy import inspect
from sqlalchemy import Integer
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy import Table
from sqlalchemy.ext.associationproxy import AmbiguousAssociationProxyInstance
from sqlalchemy.ext.associationproxy import association_proxy
from sqlalchemy.ext.associationproxy import AssociationProxy
from sqlalchemy.ext.associationproxy import AssociationProxyInstance
from sqlalchemy.ext.associationproxy import ObjectAssociationProxyInstance
from sqlalchemy.ext.automap import classname_for_table
from sqlalchemy.ext.automap import name_for_collection_relationship
from sqlalchemy.ext.automap import name_for_scalar_relationship
from sqlalchemy.orm import composite
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import foreign
from sqlalchemy.orm import MANYTOONE
from sqlalchemy.orm import Mapper
from sqlalchemy.orm import ONETOMANY
from sqlalchemy.orm import relationship
from sqlalchemy.orm import RelationshipProperty
from sqlalchemy.orm import remote
from sqlalchemy.orm import synonym
from sqlalchemy.orm.attributes import History
from sqlalchemy.orm.interfaces import MANYTOMANY
from sqlalchemy.sql import ColumnElement
from sqlalchemy.util.langhelpers import _symbol
from typing_extensions import assert_type

Base: Any = declarative_base()

LINK = Table(
    "link",
    Base.metadata,
    Column("user_id", ForeignKey("user.id")),
    Column("tag_id", ForeignKey("tag.id")),
)


class Tag(Base):  # E[mypy]
    __tablename__ = "tag"

    id = Column(Integer, primary_key=True)
    name = Column(String)
    users: "RelationshipProperty[List[User]]" = relationship(
        "User", secondary=LINK, back_populates="tags"
    )


class Point:
    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y

    def __composite_values__(self) -> Tuple[int, int]:
        return self.x, self.y


class User(Base):  # E[mypy]
    __tablename__ = "user"

    id = Column(Integer, primary_key=True)
    parent_id = Column(Integer, ForeignKey("user.id"))
    x = Column(Integer)
    y = Column(Integer)
    tags: "RelationshipProperty[List[Tag]]" = relationship(
        "Tag", secondary=LINK, back_populates="users"
    )
    parent: "RelationshipProperty[User]" = relationship(
        "User", remote_side=[id]
    )
    children: "RelationshipProperty[List[User]]" = relationship(
        "User",
        primaryjoin=lambda: remote(foreign(User.parent_id)) == User.id,
        viewonly=True,
        cascade="refresh-expire",
    )
    point = composite(Point, x, y)
    other_x: Any = synonym("x")
    tag_names: List[str] = association_proxy("tags", "name")
    tag_names_2 = association_proxy("tags", "name")
    parent_children = association_proxy("parent", "children")
    parent_parent = association_proxy("parent", "parent")


def test_annotated_columns() -> None:
    column = User.__table__.c.id
    first: "Column[Integer]" = Column("a", Integer)
    assert_type(foreign(first), "Column[Integer, Any]")
    assert_type(remote(first), "Column[Integer, Any]")
    assert_type(foreign(first) == remote(first), "ColumnElement[Boolean]")
    assert foreign(column).name == "id"


def test_direction() -> None:
    relationships = inspect(User).relationships
    direction = relationships.parent.direction
    assert_type(direction, _symbol)
    assert_type(direction.name, str)
    assert direction is MANYTOONE and direction.name == "MANYTOONE"
    assert relationships.children.direction in (ONETOMANY, MANYTOMANY)


def test_relationship() -> None:
    children = inspect(User).relationships["children"]
    tags = inspect(User).relationships["tags"]
    assert_type(children.primaryjoin, "ColumnElement[Boolean]")
    assert_type(children.secondaryjoin, "Optional[ColumnElement[Boolean]]")
    assert_type(children.viewonly, bool)
    assert_type(children.single_parent, bool)
    assert_type(children.sync_backref, "Optional[bool]")
    assert_type(children.remote_side, "Set[Column[Any]]")
    assert_type(
        children.local_remote_pairs, "List[Tuple[Column[Any], Column[Any]]]"
    )
    assert_type(children.cascade.delete_orphan, bool)
    assert children.viewonly and children.secondary is None
    assert [column.name for column in children.remote_side] == ["parent_id"]
    ((local, remote_column),) = children.local_remote_pairs
    assert local.name == "id" and remote_column.name == "parent_id"
    assert children.secondaryjoin is None and tags.secondaryjoin is not None
    # Any, a FromClause does not have a name
    assert_type(tags.secondary, "Optional[Any]")
    assert tags.secondary is not None and tags.secondary.name == "link"


def test_column_property() -> None:
    prop = inspect(User).column_attrs["x"]
    assert_type(prop.columns, "List[Any]")
    assert_type(prop.deferred, bool)
    assert_type(prop.group, "Optional[str]")
    assert_type(prop.doc, "Optional[str]")
    assert_type(prop.info, "Dict[Any, Any]")
    assert_type(prop.active_history, bool)
    assert_type(prop.expire_on_flush, bool)
    assert_type(prop.raiseload, bool)
    assert_type(prop.instrument, bool)
    # an item can be a Label, but it is a Column most of the time
    column: "Column[Any]" = prop.columns[0]
    assert column.name == "x" and not prop.deferred


def test_composite_and_synonym() -> None:
    point = inspect(User).composites["point"]
    assert_type(point.columns, "List[Any]")
    assert_type(point.props, "List[Any]")
    assert_type(point.attrs, "Tuple[Any, ...]")
    assert_type(point.group, "Optional[str]")
    assert_type(point.deferred, bool)
    assert_type(point.active_history, bool)
    assert_type(point.info, "Dict[Any, Any]")
    assert_type(point.key, str)
    user = User(x=1, y=2)
    state = inspect(user)
    assert_type(point.get_history(state, state.dict), History)
    assert user.point.x == 1
    assert [column.name for column in point.columns] == ["x", "y"]
    other = inspect(User).synonyms["other_x"]
    assert_type(other.name, str)
    assert_type(other.map_column, "Optional[bool]")
    assert_type(other.doc, "Optional[str]")
    assert_type(other.uses_objects, bool)
    assert_type(other.info, "Dict[Any, Any]")
    assert_type(other.get_history(state, state.dict), History)
    assert other.get_history(state, state.dict).added == [1]
    assert_type(other.parent, Mapper)
    assert other.name == "x" and other.parent is inspect(User)


def test_association_proxy() -> None:
    user = User()
    user.tags.append(Tag(name="a"))
    assert user.tag_names == ["a"]
    user.tag_names_2.remove("a")
    assert user.tags == []
    # the attribute without an annotation can be used in a query
    assert_type(User.tag_names_2.any(Tag.name == "a"), Any)
    assert "EXISTS" in str(select(User).where(User.tag_names_2.contains("a")))


def test_association_proxy_objects() -> None:
    proxy: AssociationProxy = inspect(User).all_orm_descriptors["tag_names"]
    assert_type(proxy.target_collection, str)
    assert_type(proxy.value_attr, str)
    assert_type(proxy.key, str)
    assert_type(proxy.info, "Dict[Any, Any]")
    assert_type(proxy.creator, "Optional[Callable[..., Any]]")
    assert_type(proxy.cascade_scalar_deletes, bool)
    assert proxy.target_collection == "tags" and proxy.value_attr == "name"
    instance = proxy.for_class(User)
    assert_type(instance, AssociationProxyInstance)
    assert_type(instance.target_class, "Type[Any]")
    assert_type(instance.owning_class, "Type[Any]")
    assert_type(instance.target_collection, str)
    assert_type(instance.value_attr, str)
    assert_type(instance.scalar, bool)
    assert_type(instance.info, "Dict[Any, Any]")
    assert_type(instance.any(Tag.name == "a"), "ColumnElement[Boolean]")
    assert_type(instance.key, str)
    assert_type(instance.attr, "Tuple[Any, Any]")
    assert instance.parent is proxy
    assert instance.target_class is Tag and instance.owning_class is User
    assert not instance.scalar


def test_association_proxy_of_relationship() -> None:
    proxy: AssociationProxy = inspect(User).all_orm_descriptors[
        "parent_children"
    ]
    instance = proxy.for_class(User)
    assert isinstance(instance, ObjectAssociationProxyInstance)
    assert_type(instance.contains(User(id=1)), "ColumnElement[Boolean]")
    assert "EXISTS" in str(instance.contains(User(id=1)))
    scalar: AssociationProxy = inspect(User).all_orm_descriptors[
        "parent_parent"
    ]
    condition = scalar.for_class(User).has(User.id == 1)
    assert_type(condition, "ColumnElement[Boolean]")
    assert "EXISTS" in str(condition)


def ambiguous(instance: AmbiguousAssociationProxyInstance) -> None:
    # the class of the value is not known, this is always an error
    assert_type(instance.any(), NoReturn)


def ambiguous_has(instance: AmbiguousAssociationProxyInstance) -> None:
    assert_type(instance.has(), NoReturn)


def test_automap_names() -> None:
    table = User.__table__
    (constraint,) = table.foreign_key_constraints
    scalar = name_for_scalar_relationship(Base, User, Tag, constraint)
    collection = name_for_collection_relationship(Base, User, Tag, constraint)
    assert_type(classname_for_table(Base, "user", table), str)
    assert_type(scalar, str)
    assert_type(collection, str)
    assert classname_for_table(Base, "user", table) == "user"
    assert scalar == "tag" and collection == "tag_collection"


if TYPE_CHECKING:
    PROP = inspect(User).relationships["tags"]
    viewonly: str = PROP.viewonly  # E
    PROP.direction.nam  # E
    PROP.secondaryjoin.left  # E
    PROP.remote_side[0]  # E
    text: str = foreign(Column("a", Integer))  # E
    group: int = inspect(User).column_attrs["x"].group  # E
