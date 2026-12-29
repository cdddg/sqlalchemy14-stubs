"""The attribute of a class for column_property() has the operators of a column."""

from typing import Any
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import ForeignKey
from sqlalchemy import Integer
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy.orm import aliased
from sqlalchemy.orm import column_property
from sqlalchemy.orm import deferred
from sqlalchemy.orm import registry
from sqlalchemy.orm import relationship
from sqlalchemy.orm import Session
from sqlalchemy.orm import synonym

reg: registry = registry()


@reg.mapped
class Item:
    __tablename__ = "item"
    id = Column(Integer, primary_key=True)
    parent_id = Column(Integer, ForeignKey("item.id"))
    # the plugin needs an annotation to know the class
    total = column_property(id + 1)  # E[mypy-plugin]
    note = deferred(Column(String))
    number = synonym("id")  # E[mypy-plugin]
    parent = relationship("Item", remote_side=[id])  # E[mypy-plugin]


def add_items(session: Session) -> None:
    first, second = Item(), Item()
    first.note, second.note = "a", "b"
    second.parent = first
    session.add_all([first, second])
    session.flush()


def test_operators() -> None:
    engine = create_engine("sqlite://")
    reg.metadata.create_all(engine)
    with Session(engine) as session:
        add_items(session)

        def ids(*where: Any) -> Any:
            return (
                session.execute(select(Item.id).where(*where)).scalars().all()
            )

        assert ids(Item.total > 2) == [2]
        assert ids(Item.total == 2) == [1]
        assert ids(Item.total != 2, Item.total <= 3) == [2]
        assert ids(Item.total + 1 == 3) == [1]
        assert ids(10 - Item.total * 2 < 5) == [2]
        assert ids(Item.note == "b") == [2]
        assert ids(Item.number >= 2) == [2]
        parent = session.get(Item, 1)
        assert ids(Item.parent == parent) == [2]
        other = aliased(Item)
        stmt = select(other.id).where(other.total > 2)
        assert session.execute(stmt).scalars().all() == [2]
        assert len({Item.total, Item.note}) == 2


if TYPE_CHECKING:
    # Any with the plugin, see above
    Item.total @ 2  # E[mypy,pyright,pyrefly]
    Item.total > 1 > 2 @ 3  # E
