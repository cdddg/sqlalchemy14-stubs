"""The arguments of relationship(), backref() and aliased()."""

from typing import Any
from typing import List
from typing import Optional
from typing import Set
from typing import Type
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import ForeignKey
from sqlalchemy import Integer
from sqlalchemy import select
from sqlalchemy import Table
from sqlalchemy.orm import aliased
from sqlalchemy.orm import backref
from sqlalchemy.orm import CascadeOptions
from sqlalchemy.orm import class_mapper
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import Mapper
from sqlalchemy.orm import registry
from sqlalchemy.orm import relationship
from sqlalchemy.orm import RelationshipProperty
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from sqlalchemy.sql.selectable import AliasedReturnsRows
from typing_extensions import assert_type

reg: registry = registry()
links = Table(
    "links",
    reg.metadata,
    Column("user_id", ForeignKey("user.id"), primary_key=True),
    Column("group_id", ForeignKey("group.id"), primary_key=True),
)


@reg.mapped
class Group:
    __table__ = Table(
        "group", reg.metadata, Column("id", Integer, primary_key=True)
    )
    id: Mapped[int]
    users: "RelationshipProperty[List[User]]"


@reg.mapped
class User:
    __table__ = Table(
        "user",
        reg.metadata,
        Column("id", Integer, primary_key=True),
        Column("parent_id", ForeignKey("user.id")),
    )
    id: Mapped[int]
    parent_id: Mapped[Optional[int]]
    parent: "RelationshipProperty[Optional[User]]" = relationship(
        "User",
        remote_side=[__table__.c.id],
        back_populates="children",
        post_update=True,
        innerjoin=False,
        lazy="select",
        join_depth=2,
    )
    children: "RelationshipProperty[List[User]]" = relationship(
        lambda: User,
        back_populates="parent",
        cascade="all, delete-orphan",
        passive_deletes=True,
        passive_updates=False,
        single_parent=True,
        order_by=lambda: User.id,
        uselist=True,
        doc="a",
        info={"b": 1},
        active_history=True,
        cascade_backrefs=False,
    )
    groups: "RelationshipProperty[Set[Group]]" = relationship(
        "Group",
        secondary=links,
        collection_class=set,
        backref=backref("users", lazy="selectin"),
    )
    other: "RelationshipProperty[List[User]]" = relationship(
        "User", viewonly=True, overlaps="children,parent"
    )


def new_session() -> Session:
    engine = create_engine("sqlite://", poolclass=StaticPool)
    reg.metadata.create_all(engine)
    return Session(engine)


def test_relationship() -> None:
    with new_session() as session:
        user, child = User(), User()
        user.children.append(child)
        user.groups.add(Group())
        session.add(user)
        session.commit()
        assert child.parent_id == user.id
        assert session.query(Group).one().users == [user]
        user.children.remove(child)
        session.commit()
        assert session.query(User).count() == 1


def test_attributes() -> None:
    def check(property_: "RelationshipProperty[Any]") -> None:
        assert_type(property_.mapper, Mapper)
        assert_type(property_.cascade, CascadeOptions)
        assert property_.mapper.class_ is Group
        assert property_.cascade.save_update

    check(class_mapper(User).get_property("groups"))


def test_aliased() -> None:
    with new_session() as session:
        session.add(User())
        session.commit()
        other = aliased(User, name="a", flat=False)
        assert_type(other, "Type[User]")
        assert session.query(other).where(other.id == 1).count() == 1
        subquery = select(User).subquery()
        assert_type(
            aliased(User, subquery, name="a", adapt_on_names=True),
            "Type[User]",
        )
        assert_type(aliased(subquery, name="a"), AliasedReturnsRows)


if TYPE_CHECKING:
    relationship("User", uselist="no")  # E
    relationship("User", viewonly="no")  # E
    relationship("User", info=[])  # E
    relationship("User", join_depth="1")  # E
    relationship("User", wrong=1)  # E
    backref()  # E
    aliased()  # E
