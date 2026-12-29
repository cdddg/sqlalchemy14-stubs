"""aliased() has the type of its argument."""

from typing import Any
from typing import Callable
from typing import List
from typing import Optional
from typing import Type
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import ForeignKey
from sqlalchemy import func
from sqlalchemy import Integer
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy import Table
from sqlalchemy import true
from sqlalchemy.engine import Engine
from sqlalchemy.orm import aliased
from sqlalchemy.orm import class_mapper
from sqlalchemy.orm import DeclarativeMeta
from sqlalchemy.orm import registry
from sqlalchemy.orm import relationship
from sqlalchemy.orm import Session
from sqlalchemy.sql.expression import AliasedReturnsRows
from sqlalchemy.sql.expression import FromClause
from typing_extensions import assert_type

reg: registry = registry()


@reg.mapped
class Group:
    __tablename__ = "group"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    parent_id = Column(Integer, ForeignKey("group.id"))
    parent = relationship("Group", remote_side="Group.id")  # E[mypy-plugin]


table = Table("item", reg.metadata, Column("id", Integer, primary_key=True))


def engine_with_groups() -> Engine:
    engine = create_engine("sqlite://")
    reg.metadata.create_all(engine)
    with Session(engine) as session:
        parent, child = Group(), Group()
        parent.id, parent.name = 1, "parent"
        child.id, child.name, child.parent_id = 2, "child", 1
        session.add_all([parent, child])
        session.commit()
    return engine


def test_class() -> None:
    parent = aliased(Group)
    assert_type(parent, Type[Group])
    stmt = (
        select(Group.name, parent.name.label("parent_name"))
        .join(parent, Group.parent_id == parent.id)
        .where(parent.name.like("p%"))
        .order_by(parent.name.desc())
    )
    with Session(engine_with_groups()) as session:
        assert session.execute(stmt).all() == [("child", "parent")]


def test_relationship() -> None:
    parent = aliased(Group, name="p", flat=True)
    stmt = select(Group).join(Group.parent.of_type(parent))
    assert "AS p ON p.id" in str(stmt)
    assert "AS p ON p.id" in str(select(Group).join(parent, Group.parent))


def test_unknown_class() -> None:
    def names(class_: type, meta: DeclarativeMeta) -> List[str]:
        # nothing is known about the attributes of these classes
        other = aliased(class_)
        stmt = select(class_).join(other, other.id == other.parent_id)
        assert "JOIN" in str(select(aliased(meta)).join(other, true()))
        query = session.query(class_)
        assert_type(query.one, Callable[[], Any])
        assert "JOIN" in str(stmt)
        return [group.name for group in query]

    with Session(engine_with_groups()) as session:
        any_class: Any = Group
        assert names(Group, any_class) == ["parent", "child"]


def test_alias_of_alias() -> None:
    assert_type(aliased(aliased(Group)), Type[Group])


def test_subquery() -> None:
    subquery = select(Group).where(Group.id > 1).subquery()
    newer = aliased(Group, subquery)
    assert_type(newer, Type[Group])
    with Session(engine_with_groups()) as session:
        group = session.execute(select(newer)).scalars().one()
        assert group.name == "child"
    total = select(func.max(Group.id).label("id")).subquery()
    by_name = aliased(Group, alias=total, adapt_on_names=True)
    assert "max(" in str(select(by_name.id))


def test_from_clause() -> None:
    alias = aliased(table, name="i")
    assert_type(alias, AliasedReturnsRows)
    assert alias.name == "i"
    assert "FROM item AS i" in str(select(alias.c.id))
    assert_type(aliased(select(table).subquery()), AliasedReturnsRows)
    assert_type(aliased(table, flat=True), FromClause)


def test_mapper() -> None:
    alias = aliased(class_mapper(Group))
    assert "group_1.name" in str(select(alias.name))


def test_function_with_a_class() -> None:
    def names(entity: Type[Group]) -> str:
        return str(select(entity.name))

    assert "group_1.name" in names(aliased(Group))


if TYPE_CHECKING:
    anything: Any = None
    optional: Optional[str] = None
    aliased(Group, name=optional)
    assert_type(aliased(anything), Any)
    aliased(Group).no_such_column  # E
    aliased()  # E
    aliased(5)  # E
    aliased(Group, 5)  # E
    aliased(Group, name=5)  # E
    aliased(table, adapt_on_names=True)  # E
