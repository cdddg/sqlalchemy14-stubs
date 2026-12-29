"""`sqlalchemy/sqlalchemy2-stubs#207`: any() and has() on a relationship."""

from typing import Any
from typing import Dict
from typing import List
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import ForeignKey
from sqlalchemy import Integer
from sqlalchemy import select
from sqlalchemy import Table
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import registry
from sqlalchemy.orm import relationship
from typing_extensions import assert_type

reg: registry = registry()


@reg.mapped
class User:
    __table__ = Table(
        "user", reg.metadata, Column("id", Integer, primary_key=True)
    )
    __mapper_args__: Dict[str, Any] = {
        "properties": {
            "addresses": relationship("Address", back_populates="user")
        }
    }
    id: Mapped[int]
    addresses: Mapped[List["Address"]]


@reg.mapped
class Address:
    __table__ = Table(
        "address",
        reg.metadata,
        Column("id", Integer, primary_key=True),
        Column("user_id", ForeignKey("user.id")),
    )
    __mapper_args__: Dict[str, Any] = {
        "properties": {
            "user": relationship("User", back_populates="addresses")
        }
    }
    id: Mapped[int]
    user: Mapped[User]


def test_any() -> None:
    stmt = select(User.id).where(User.addresses.any(Address.id == 1))
    assert "EXISTS" in str(stmt)
    stmt = select(User.id).where(~User.addresses.any())
    assert "NOT (EXISTS" in str(stmt)


def test_has() -> None:
    stmt = select(Address.id).where(Address.user.has(User.id == 1))
    assert "EXISTS" in str(stmt)
    stmt = select(Address.id).where(Address.user.has(id=1))
    assert "EXISTS" in str(stmt)


def test_other_operators() -> None:
    stmt = select(User.id).where(User.addresses.contains(Address()))
    assert "WHERE" in str(stmt)
    stmt = select(User.id).join(User.addresses.of_type(Address))
    assert "JOIN address" in str(stmt)
    stmt = select(User.id).join(User.addresses.and_(Address.id == 1))
    assert "JOIN address" in str(stmt)


def test_instance() -> None:
    user = User()
    assert_type(user.addresses, List[Address])
    assert user.addresses == []


if TYPE_CHECKING:
    User().addresses.any()  # E
    Address().user.has()  # E
