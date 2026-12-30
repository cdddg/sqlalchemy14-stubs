"""inspect() of a class, and the functions that return a Mapper."""

from typing import Any
from typing import Dict
from typing import Iterator
from typing import List
from typing import Optional
from typing import Tuple
from typing import Type
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import ForeignKey
from sqlalchemy import inspect
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import Table
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.ext.hybrid import HYBRID_PROPERTY
from sqlalchemy.orm import class_mapper
from sqlalchemy.orm import ColumnProperty
from sqlalchemy.orm import CompositeProperty
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import InstanceState
from sqlalchemy.orm import Mapper
from sqlalchemy.orm import MapperProperty
from sqlalchemy.orm import object_mapper
from sqlalchemy.orm import relationship
from sqlalchemy.orm import RelationshipProperty
from sqlalchemy.orm import synonym
from sqlalchemy.orm import SynonymProperty
from sqlalchemy.sql.base import ColumnCollection
from sqlalchemy.util import ImmutableProperties
from typing_extensions import assert_type

Base: Any = declarative_base()


class Tag(Base):  # E[mypy]
    __tablename__ = "tag"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("user.id"))


class User(Base):  # E[mypy]
    __tablename__ = "user"
    id = Column(Integer, primary_key=True)
    kind = Column(String)
    tags = relationship("Tag")  # E[mypy-plugin]
    other_id = synonym("id")  # E[mypy-plugin]
    __mapper_args__ = {"polymorphic_on": kind, "polymorphic_identity": "user"}

    @hybrid_property
    def next_id(self) -> int:
        return 1

    def to_dict(self) -> Dict[str, Any]:
        columns = inspect(self).mapper.column_attrs
        return {column.key: getattr(self, column.key) for column in columns}


class Admin(User):
    __mapper_args__ = {"polymorphic_identity": "admin"}


def test_functions() -> None:
    assert_type(inspect(User), Mapper)
    assert_type(class_mapper(User), Mapper)
    assert_type(object_mapper(User()), Mapper)
    assert_type(inspect(User).mapper, Mapper)
    assert_type(inspect(User).entity, "Type[Any]")
    assert inspect(User) is class_mapper(User) is object_mapper(User())
    assert User(id=1, kind="a").to_dict() == {"id": 1, "kind": "a"}


def test_table() -> None:
    mapper = inspect(User)
    assert_type(mapper.class_, "Type[Any]")
    assert_type(mapper.columns, "ColumnCollection[Column[Any]]")
    assert_type(mapper.c.id, "Column[Any]")
    assert_type(mapper.columns["id"], "Column[Any]")
    assert_type(mapper.primary_key, "Tuple[Column[Any], ...]")
    assert_type(mapper.tables, "List[Table]")
    assert [column.name for column in mapper.columns] == ["id", "kind"]
    assert [column.name for column in mapper.primary_key] == ["id"]
    assert [table.name for table in mapper.tables] == ["user"]
    # a Table, or another FromClause
    assert mapper.local_table.name == "user"
    assert mapper.persist_selectable.c.keys() == ["id", "kind"]
    assert mapper.selectable.primary_key.columns.keys() == ["id"]


def test_properties() -> None:
    mapper = inspect(User)
    assert_type(mapper.attrs, "ImmutableProperties[str, Any]")
    assert_type(
        mapper.column_attrs, "ImmutableProperties[str, ColumnProperty]"
    )
    assert_type(
        mapper.relationships,
        "ImmutableProperties[str, RelationshipProperty[Any]]",
    )
    assert_type(mapper.attrs.id, Any)
    assert_type(mapper.relationships["tags"], "RelationshipProperty[Any]")
    assert_type(mapper.has_property("id"), bool)
    assert_type(mapper.iterate_properties, "Iterator[MapperProperty[Any]]")
    assert mapper.column_attrs.keys() == ["id", "kind"]
    assert [prop.key for prop in mapper.relationships] == ["tags"]
    assert mapper.relationships.tags.mapper.class_ is Tag
    assert mapper.relationships.tags.uselist
    assert_type(
        mapper.synonyms, "ImmutableProperties[str, SynonymProperty[Any]]"
    )
    assert_type(
        mapper.composites, "ImmutableProperties[str, CompositeProperty[Any]]"
    )
    assert mapper.synonyms.keys() == ["other_id"]
    assert mapper.composites.keys() == []
    assert mapper.has_property("id") and not mapper.has_property("next_id")
    assert len(list(mapper.iterate_properties)) == 4
    # the class of the result is known to the caller
    column: ColumnProperty = mapper.get_property("id")
    same_column: ColumnProperty = mapper.attrs.id
    tags: "RelationshipProperty[Any]" = mapper.get_property("tags")
    assert column.columns[0].name == "id"
    assert tags.mapper.class_ is Tag
    assert mapper.get_property_by_column(mapper.c.id) is column
    assert same_column is column


def test_descriptors() -> None:
    descriptors = inspect(User).all_orm_descriptors
    names = [
        name
        for name, descriptor in descriptors.items()
        if descriptor.extension_type is HYBRID_PROPERTY
    ]
    assert_type(names, List[str])
    assert names == ["next_id"]


def test_inheritance() -> None:
    user, admin = inspect(User), inspect(Admin)
    assert_type(admin.inherits, "Optional[Mapper]")
    assert_type(admin.base_mapper, Mapper)
    assert_type(admin.primary_mapper(), Mapper)
    assert_type(admin.primary_base_mapper, Mapper)
    assert_type(admin.isa(user), bool)
    assert_type(admin.is_sibling(user), bool)
    assert_type(admin.common_parent(user), bool)
    assert_type(admin.concrete, bool)
    assert_type(user.polymorphic_map, "Dict[Any, Mapper]")
    assert_type(list(admin.iterate_to_root()), "List[Mapper]")
    assert_type(list(user.self_and_descendants), "List[Mapper]")
    assert_type(list(user.polymorphic_iterator()), "List[Mapper]")
    assert admin.inherits is user
    assert user.inherits is None
    assert admin.base_mapper is user
    assert admin.isa(user) and not user.isa(admin)
    assert user.polymorphic_map["admin"] is admin
    assert list(admin.iterate_to_root()) == [admin, user]
    assert list(user.self_and_descendants) == [user, admin]
    assert list(user.polymorphic_iterator()) == [user, admin]


def test_cascade() -> None:
    user, tag = User(), Tag()
    user.tags = [tag]
    objects = inspect(User).cascade_iterator("save-update", inspect(user))
    assert_type(
        objects, "Iterator[Tuple[Any, Mapper, InstanceState, Dict[str, Any]]]"
    )
    assert [row[0] for row in objects] == [tag]
    tags: "RelationshipProperty[Any]" = inspect(User).get_property("tags")
    state = inspect(user)
    assert_type(
        tags.cascade_iterator("save-update", state, state.dict, set()),
        "Iterator[Tuple[Any, Mapper, Any, Dict[str, Any]]]",
    )


def test_identity() -> None:
    mapper = inspect(User)
    user = User(id=1)
    assert_type(mapper.primary_key_from_instance(user), "Tuple[Any, ...]")
    assert_type(
        mapper.identity_key_from_instance(user),
        "Tuple[Type[Any], Tuple[Any, ...], Optional[Any]]",
    )
    assert_type(
        mapper.identity_key_from_primary_key((1,)),
        "Tuple[Type[Any], Tuple[Any, ...], Optional[Any]]",
    )
    assert_type(
        mapper.identity_key_from_row({mapper.c.id: 1}),
        "Tuple[Type[Any], Tuple[Any, ...], Optional[Any]]",
    )
    assert mapper.primary_key_from_instance(user) == (1,)
    assert mapper.identity_key_from_instance(user) == (User, (1,), None)
    assert mapper.identity_key_from_primary_key((1,)) == (User, (1,), None)


if TYPE_CHECKING:
    inspect(User).colums  # E
    class_mapper(User).primary_ky  # E
    # can be None
    inspect(User).inherits.class_  # E
    name: int = inspect(User).primary_key[0].name  # E
    inspect(User).isa(User)  # E
    inspect(User).has_property(1)  # E
