"""The conditions of a relationship, and the properties of an attribute."""

from typing import Any
from typing import Dict
from typing import List
from typing import Optional
from typing import TYPE_CHECKING
from typing import Union

from sqlalchemy import Boolean
from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import ForeignKey
from sqlalchemy import inspect
from sqlalchemy import Integer
from sqlalchemy import or_
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy.orm import aliased
from sqlalchemy.orm import contains_eager
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import joinedload
from sqlalchemy.orm import Mapper
from sqlalchemy.orm import relationship
from sqlalchemy.orm import RelationshipProperty
from sqlalchemy.orm import selectinload
from sqlalchemy.orm import Session
from sqlalchemy.orm.attributes import History
from sqlalchemy.orm.attributes import InstrumentedAttribute
from sqlalchemy.orm.attributes import PASSIVE_OFF
from sqlalchemy.orm.attributes import QueryableAttribute
from sqlalchemy.orm.interfaces import PropComparator
from sqlalchemy.orm.util import AliasedInsp
from sqlalchemy.sql import ColumnElement
from sqlalchemy.sql.elements import Label
from typing_extensions import assert_type

Base: Any = declarative_base()


class Tag(Base):  # E[mypy]
    __tablename__ = "tag"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("user.id"))
    name = Column(String, nullable=False)
    user: "RelationshipProperty[User]" = relationship(
        "User", back_populates="tags"
    )


class User(Base):  # E[mypy]
    __tablename__ = "user"
    id = Column(Integer, primary_key=True)
    tags: "RelationshipProperty[List[Tag]]" = relationship(
        "Tag", back_populates="user"
    )
    # no annotation
    other_tags = relationship("Tag", viewonly=True)  # E[mypy-plugin]


def users(*conditions: "ColumnElement[Boolean]") -> List[Optional[int]]:
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add(User(id=1))
        session.add(Tag(id=1, name="a", user_id=1))
        session.add(Tag(id=2, name="b", user_id=1))
        session.add(User(id=2))
        session.commit()
        stmt = select(User.id).where(*conditions).order_by(User.id)
        return list(session.execute(stmt).scalars())


def test_any() -> None:
    if TYPE_CHECKING:
        assert_type(User.tags.any(), "ColumnElement[Boolean]")
        assert_type(User.other_tags.any(), "ColumnElement[Boolean]")
    conditions = [User.id > 0]
    conditions.append(User.tags.any())
    conditions.append(User.tags.any(Tag.name == "a"))
    conditions.append(User.tags.any(name="b"))
    conditions.append(User.other_tags.any())
    assert users(*conditions) == [1]
    assert users(~User.tags.any()) == [2]
    assert users(or_(User.tags.any(), User.id == 2)) == [1, 2]


def test_has() -> None:
    if TYPE_CHECKING:
        assert_type(Tag.user.has(), "ColumnElement[Boolean]")
    assert users(User.tags.any(Tag.user.has(User.id == 1))) == [1]
    assert users(User.tags.any(Tag.user.has(id=2))) == []


def test_contains() -> None:
    if TYPE_CHECKING:
        assert_type(User.tags.contains(Tag()), "ColumnElement[Boolean]")
    assert users(User.tags.contains(Tag(id=1, user_id=1))) == [1]


def test_of_type() -> None:
    if TYPE_CHECKING:
        tags = User.tags.of_type(Tag)
        assert_type(tags, "RelationshipProperty[List[Tag]]")  # E[mypy-plugin]
    other = aliased(Tag)
    stmt = (
        select(User.id).join(User.tags.of_type(other)).where(other.name == "a")
    )
    assert "JOIN tag AS tag_1" in str(stmt)
    assert users(User.tags.of_type(Tag).any(Tag.name == "a")) == [1]
    joinedload(User.tags.of_type(Tag)).joinedload(Tag.user)


def test_and() -> None:
    if TYPE_CHECKING:
        tags = User.tags.and_(Tag.id == 1)
        assert_type(tags, "RelationshipProperty[List[Tag]]")  # E[mypy-plugin]
    stmt = select(User.id).join(User.tags.and_(Tag.name == "a"))
    assert "AND tag.name = :name_1" in str(stmt)
    selectinload(User.tags.and_(Tag.name == "a"))
    contains_eager(User.tags.and_(Tag.name == "a"))


def test_attribute() -> None:
    if TYPE_CHECKING:
        assert_type(User.tags.key, str)
    assert User.tags.key == "tags"
    assert User.tags.property.mapper.class_ is Tag
    attribute: InstrumentedAttribute = getattr(User, "id")
    assert attribute.property.columns[0].name == "id"
    assert attribute.parent.class_ is User
    assert attribute.expression.name == "id"
    attribute.info["a"] = 1
    assert isinstance(User.tags, QueryableAttribute)


def test_functions_of_attribute() -> None:
    user = User(id=1)
    attribute: InstrumentedAttribute = getattr(User, "id")
    assert_type(attribute.get_history(user, PASSIVE_OFF), History)
    if TYPE_CHECKING:
        assert_type(attribute.hasparent(inspect(user)), bool)
    assert_type(attribute.label("a"), "Label[Any]")
    assert_type(attribute.key, str)
    tags: InstrumentedAttribute = getattr(User, "tags")
    assert_type(tags.of_type(Tag), InstrumentedAttribute)
    assert_type(tags.and_(Tag.id == 1), InstrumentedAttribute)
    assert attribute.get_history(user, PASSIVE_OFF).added == [1]


def test_comparator() -> None:
    comparator: RelationshipProperty.Comparator = getattr(
        User.tags, "comparator"
    )
    assert_type(comparator.mapper, Mapper)
    assert_type(comparator.property, "RelationshipProperty[Any]")
    assert_type(comparator.any(), "ColumnElement[Boolean]")
    assert_type(comparator.any(Tag.id == 1), "ColumnElement[Boolean]")
    assert_type(comparator.of_type(Tag), "RelationshipProperty.Comparator")
    assert_type(
        comparator.and_(Tag.id == 1), "RelationshipProperty.Comparator"
    )
    assert comparator.mapper is inspect(Tag)
    assert_type(comparator.entity, "Union[AliasedInsp, Mapper]")
    assert_type(comparator.info, "Dict[Any, Any]")
    assert comparator.entity is inspect(Tag)
    assert comparator.property.key == "tags"


def test_base_of_comparators() -> None:
    comparator: PropComparator = getattr(User.tags, "comparator")
    assert_type(comparator.any(name="a"), "ColumnElement[Boolean]")
    assert_type(comparator.of_type(Tag), PropComparator)
    assert_type(comparator.and_(Tag.id == 1), PropComparator)
    if TYPE_CHECKING:
        assert_type(comparator.has(name="a"), "ColumnElement[Boolean]")
        assert_type(
            comparator.any_op(comparator, Tag.id == 1),
            "ColumnElement[Boolean]",
        )
        assert_type(
            comparator.has_op(comparator, Tag.id == 1),
            "ColumnElement[Boolean]",
        )
        assert_type(
            comparator.adapt_to_entity(inspect(aliased(User))), PropComparator
        )
    assert users(comparator.any(name="a")) == [1]


if TYPE_CHECKING:
    number: int = User.tags.any()  # E
    other_number: int = Tag.user.has()  # E
    key: int = User.tags.key  # E
