"""`sqlalchemy/sqlalchemy2-stubs#200`: relationship() without an annotation.

The mypy plugin needs an annotation to know the class, these lines are marked.
"""

from typing import Any
from typing import List
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import ForeignKey
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy.orm import composite
from sqlalchemy.orm import configure_mappers
from sqlalchemy.orm import registry
from sqlalchemy.orm import relationship
from sqlalchemy.orm import RelationshipProperty
from sqlalchemy.orm import synonym
from typing_extensions import assert_type

reg: registry = registry()


class Point:
    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y

    def __composite_values__(self) -> Any:
        return self.x, self.y


@reg.mapped
class Parent:
    __tablename__ = "parent"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    x = Column(Integer)
    y = Column(Integer)
    children = relationship("Child", back_populates="parent")  # E[mypy-plugin]
    one = relationship("Child", uselist=False)  # E[mypy-plugin]
    other_name = synonym("name")  # E[mypy-plugin]
    point = composite(Point, x, y)


@reg.mapped
class Child:
    __tablename__ = "child"
    id = Column(Integer, primary_key=True)
    parent_id = Column(Integer, ForeignKey("parent.id"))
    parent = relationship(Parent, back_populates="children")  # E[mypy-plugin]


def test_types() -> None:
    children = relationship("Child")
    assert_type(children, "RelationshipProperty[Any]")
    assert isinstance(children, RelationshipProperty)
    assert_type(relationship(Parent), "RelationshipProperty[Any]")


def test_explicit_annotation() -> None:
    children: "RelationshipProperty[List[Child]]" = relationship("Child")
    assert children.argument == "Child"


def test_subclass() -> None:
    if TYPE_CHECKING:
        base = RelationshipProperty[Any]
    else:
        base = RelationshipProperty

    class MyRelationship(base):
        inherit_cache = True

    children = MyRelationship("Child")
    assert_type(children, MyRelationship)
    assert type(children) is MyRelationship


def test_configure() -> None:
    configure_mappers()
    assert "parent.id = child.parent_id" in str(Parent.children == None)


if TYPE_CHECKING:
    relationship()  # E
    relationship("Child", no_such=1)  # E
    relationship("Child", uselist="yes")  # E
    synonym()  # E
    composite()  # E
