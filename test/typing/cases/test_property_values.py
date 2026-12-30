"""relationship() and the other properties, read from an instance."""

from typing import Any
from typing import List
from typing import Optional
from typing import TYPE_CHECKING
from typing import Union

from sqlalchemy import Column
from sqlalchemy import ForeignKey
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy.orm import column_property
from sqlalchemy.orm import composite
from sqlalchemy.orm import deferred
from sqlalchemy.orm import registry
from sqlalchemy.orm import relationship
from sqlalchemy.orm import synonym
from typing_extensions import assert_type

if TYPE_CHECKING:
    from sqlalchemy.orm import RelationshipProperty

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
    name = Column(String, nullable=False)
    x = Column(Integer)
    y = Column(Integer)
    # the plugin needs an annotation to know the class
    children = relationship("Child")  # E[mypy-plugin]
    other_name = synonym("name")  # E[mypy-plugin]
    next_id = column_property(id + 1)  # E[mypy-plugin]
    note = deferred(Column(String))
    point = composite(Point, x, y)


@reg.mapped
class Child:
    __tablename__ = "child"
    id = Column(Integer, primary_key=True)
    parent_id = Column(Integer, ForeignKey("parent.id"))
    # the plugin only accepts Mapped[Parent]
    parent: "RelationshipProperty[Parent]" = relationship(  # E[mypy-plugin]
        Parent, overlaps="children"
    )


class SpecialParent(Parent):
    pass


def test_read() -> None:
    parent = Parent()
    parent.name = "a"
    parent.children = [Child()]
    assert len(parent.children) == 1
    assert not parent.children[0].id
    assert parent.other_name.upper() == "A"
    assert not parent.next_id
    assert not parent.note
    child: Child = parent.children[0]  # E[mypy-plugin]
    assert not child.parent_id
    parent.point = Point(3, 4)
    assert parent.point.x == 3


def test_types() -> None:
    def check(parent: Parent) -> None:
        assert_type(parent.children, Any)  # E[mypy-plugin]
        assert_type(parent.other_name, Any)  # E[mypy-plugin]
        assert_type(parent.next_id, Union[int, Any])  # E[mypy-plugin]
        assert_type(parent.note, Optional[str])

    check(Parent())
    check(SpecialParent())


def test_annotated() -> None:
    def name(child: Child) -> str:
        assert_type(child.parent, Parent)  # E[mypy-plugin]
        return child.parent.name  # E[mypy-plugin]

    child = Child()
    child.parent = Parent()
    child.parent.name = "a"  # E[mypy-plugin]
    assert name(child) == "a"


def test_write() -> None:
    def children(parent: Parent) -> List[Child]:
        parent.children = [Child()]
        parent.children.append(Child())
        result: List[Child] = parent.children
        return result

    def move(child: Child, parent: Optional[Parent]) -> None:
        child.parent = parent

    assert len(children(Parent())) == 2
    child = Child()
    move(child, Parent())
    assert child.parent is not None
    move(child, None)
    assert child.parent is None


def test_read_from_the_class() -> None:
    children = Parent.children
    assert "parent.id = child.parent_id" in str(children.any())
    assert "parent.id = child.parent_id" in str(Child.parent.has(name="a"))
    assert Parent.children.property.key == "children"


if TYPE_CHECKING:
    Parent().no_such_property  # E
    Child().parent.no_such_column  # E[mypy,pyright,pyrefly]
    number: int = Child().parent  # E
