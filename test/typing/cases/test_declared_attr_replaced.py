"""A class can replace the declared_attr of a mixin with a value."""

# Old versions of mypy only accept another declared_attr here, new versions
# accept the value.
# mypy: disable-error-code="assignment"

from typing import Any
from typing import Dict

from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy.orm import declared_attr
from sqlalchemy.orm import registry

reg: registry = registry()


class TableMixin:
    @declared_attr
    def __tablename__(cls) -> str:
        return "generated"

    @declared_attr
    def __table_args__(cls) -> Dict[str, Any]:
        return {"comment": "generated"}


@reg.mapped
class Generated(TableMixin):
    id = Column(Integer, primary_key=True)


@reg.mapped
class Named(TableMixin):
    __tablename__ = "named"  # E[pyright]
    id = Column(Integer, primary_key=True)


def test_name() -> None:
    def name(class_: Any) -> Any:
        return class_.__table__.name

    assert name(Generated) == "generated"
    assert name(Named) == "named"
