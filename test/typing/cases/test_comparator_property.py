"""The property of a comparator, and columns that keep the FROM of a select()."""

from typing import Any
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import func
from sqlalchemy import Integer
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy.orm import column_property
from sqlalchemy.orm import ColumnProperty
from sqlalchemy.orm import registry
from sqlalchemy.orm.interfaces import PropComparator

reg: registry = registry()


def key(comparator: PropComparator) -> Any:
    return comparator.property.key


class IgnoreCase(ColumnProperty.Comparator):
    def __eq__(self, other: Any) -> Any:
        assert key(self) == "name"
        return func.lower(self.__clause_element__()) == func.lower(other)


@reg.mapped
class User:
    __tablename__ = "user"
    id = Column(Integer, primary_key=True)
    name = column_property(
        Column("name", String), comparator_factory=IgnoreCase
    )


def test_property() -> None:
    assert str(User.name == "A").startswith("lower(")


def test_with_only_columns() -> None:
    stmt = select(User.id)
    text = str(stmt.with_only_columns(func.now(), maintain_column_froms=True))
    assert text.endswith('FROM "user"')
    assert "FROM" not in str(stmt.with_only_columns(func.now()))


if TYPE_CHECKING:
    select(User.id).with_only_columns(User.id, maintain_froms=True)  # E
