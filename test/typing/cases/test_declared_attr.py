"""declared_attr in a mixin and in a mapped class."""

from typing import Any
from typing import cast
from typing import Dict
from typing import Optional
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import ForeignKey
from sqlalchemy import Integer
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy.orm import configure_mappers
from sqlalchemy.orm import declared_attr
from sqlalchemy.orm import has_inherited_table
from sqlalchemy.orm import registry
from sqlalchemy.orm import relationship
from typing_extensions import assert_type
from typing_extensions import Never

if TYPE_CHECKING:
    from sqlalchemy.orm import RelationshipProperty

reg: registry = registry()


@reg.mapped
class User:
    __tablename__ = "user"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)


class NameMixin:
    @declared_attr
    def __tablename__(cls) -> str:
        # "cls" is an instance for a type checker
        return cast(type, cls).__name__.lower()


class OwnerMixin:
    @declared_attr
    def owner_id(cls) -> "Column[Integer, None]":
        return Column(Integer, ForeignKey("user.id"))

    @declared_attr
    def label(cls) -> "Column[String, Never]":
        return Column(String, nullable=False)

    @declared_attr
    def owner(cls) -> "RelationshipProperty[User]":
        return relationship(User)


@reg.mapped
class Item(NameMixin, OwnerMixin):
    id = Column(Integer, primary_key=True)

    @declared_attr
    def __mapper_args__(cls) -> Dict[str, Any]:
        return {"eager_defaults": True}


class IdMixin:
    @declared_attr.cascading
    def id(cls) -> "Column[Integer, Never]":
        if has_inherited_table(cls):
            return Column(Integer, ForeignKey("base.id"), primary_key=True)
        return Column(Integer, primary_key=True)


@reg.mapped
class Base(IdMixin):
    __tablename__ = "base"


@reg.mapped
class Derived(Base):
    __tablename__ = "derived"


class SingleTableMixin:
    @declared_attr.cascading
    def id(cls) -> "Optional[Column[Integer, Never]]":
        # a class without its own table has no column
        if has_inherited_table(cls):
            return None
        return Column(Integer, primary_key=True)

    @declared_attr
    def __tablename__(cls) -> Optional[str]:
        return None if has_inherited_table(cls) else "animal"

    @declared_attr  # E[mypy-plugin]
    def note(cls) -> "Optional[Column[String, None]]":
        return None if has_inherited_table(cls) else Column(String)

    @declared_attr
    def __table_args__(cls) -> None:
        return None


@reg.mapped
class Animal(SingleTableMixin):
    kind = Column(String, nullable=False)
    __mapper_args__ = {"polymorphic_on": kind, "polymorphic_identity": "a"}


@reg.mapped
class Dog(Animal):
    __mapper_args__ = {"polymorphic_identity": "dog"}


def test_types() -> None:
    assert_type(Item.__tablename__, str)  # E[mypy-plugin]
    assert Item.__tablename__ == "item"
    assert Item().__tablename__ == "item"


def test_read() -> None:
    configure_mappers()
    item = Item()
    item.label = "a"
    item.owner = User()
    item.owner.name = "b"
    item.owner_id = 5
    assert item.owner_id and item.owner_id + 1 == 6
    assert item.label.upper() == "A"
    assert item.owner.name == "b"


def test_types_of_an_instance() -> None:
    def check(item: Item) -> None:
        assert_type(item.owner_id, Optional[int])
        assert_type(item.label, str)  # E[mypy-plugin]
        assert_type(item.owner, User)
        assert_type(item.__tablename__, str)  # E[mypy-plugin]
        assert item.__tablename__ == "item"
        arguments = item.__mapper_args__
        assert_type(arguments, Dict[str, Any])  # E[mypy-plugin]
        assert arguments == {"eager_defaults": True}

    check(Item())


def test_write() -> None:
    item = Item()
    item.owner_id = 3
    item.label = "a"
    assert item.owner_id == 3
    item.owner = None
    assert item.owner is None


def test_read_from_the_class() -> None:
    assert_type(Item.owner_id, "Column[Integer, None]")  # E[mypy-plugin]
    assert_type(Item.label, "Column[String, Never]")  # E[mypy-plugin]
    stmt = select(Item.owner_id).where(Item.label == "a")
    assert "WHERE item.label = :label_1" in str(stmt)
    assert "user.id = item.owner_id" in str(Item.owner.has()).replace('"', "")


def test_cascading() -> None:
    assert_type(Derived.id, "Column[Integer, Never]")
    assert "base.id = derived.id" in str(select(Derived.id, Base.id))
    assert Base().id is None


def test_no_column() -> None:
    def check(dog: Dog) -> None:
        assert_type(dog.id, int)
        assert dog.id + 1 == 2
        assert_type(dog.note, Optional[str])  # E[mypy-plugin]
        assert_type(dog.__tablename__, Optional[str])  # E[mypy-plugin]
        assert_type(dog.__table_args__, None)  # E[mypy-plugin]

    dog = Dog()
    dog.id = 1
    check(dog)
    assert "animal.id = :id_1" in str(select(Dog.note).where(Dog.id == 1))


if TYPE_CHECKING:
    Dog().id.upper()  # E

    class NoArguments:
        @declared_attr.cascading
        def __table_args__(cls) -> None: ...

    assert_type(NoArguments().__table_args__, None)
    Dog().note.upper()  # E[mypy,pyright,pyrefly]

    class NotAnnotated:
        @declared_attr
        def number(cls):  # E[mypy,mypy-plugin]
            return Column(Integer)

    # mypy does not infer the type, the other checkers do
    assert_type(NotAnnotated().number, Any)  # E[pyright,pyrefly]
    number: int = Item.__tablename__  # E[mypy,pyright,pyrefly]
    Item().no_such_attribute  # E
    item = Item()
    item.owner_id + 1  # E
    item.owner.no_such_column  # E
    declared_attr(5)  # E
    declared_attr.cascading(5)  # E
