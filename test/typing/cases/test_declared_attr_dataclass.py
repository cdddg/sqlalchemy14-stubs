"""declared_attr with a function without arguments, in a dataclass."""

from dataclasses import dataclass
from dataclasses import field
from typing import Any
from typing import List
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import ForeignKey
from sqlalchemy import Integer
from sqlalchemy.orm import configure_mappers
from sqlalchemy.orm import declared_attr
from sqlalchemy.orm import registry
from sqlalchemy.orm import relationship

reg: registry = registry()


@reg.mapped
@dataclass
class User:
    __tablename__ = "user"
    __sa_dataclass_metadata_key__ = "sa"
    id: int = field(
        init=False, metadata={"sa": Column(Integer, primary_key=True)}
    )


# the example in the documentation of declared_attr
@dataclass
class UserMixin:
    __sa_dataclass_metadata_key__ = "sa"
    user_id: int = field(
        init=False,
        metadata={"sa": declared_attr(lambda: Column(ForeignKey("user.id")))},
    )
    user: User = field(
        init=False, metadata={"sa": declared_attr(lambda: relationship(User))}
    )


@reg.mapped
@dataclass
class Address(UserMixin):
    __tablename__ = "address"
    id: int = field(
        init=False, metadata={"sa": Column(Integer, primary_key=True)}
    )


def test_dataclass() -> None:
    configure_mappers()
    names: List[str] = [column.key for column in table_of(Address).c]
    assert sorted(names) == ["id", "user_id"]


def table_of(class_: Any) -> Any:
    return class_.__table__


if TYPE_CHECKING:
    declared_attr()  # E
    declared_attr("a")  # E
