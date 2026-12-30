"""type_descriptor() accepts an object, and PickleType has impl."""

import uuid
from typing import Any
from typing import Optional
from typing import TYPE_CHECKING

from sqlalchemy import PickleType
from sqlalchemy.dialects import postgresql
from sqlalchemy.dialects import sqlite
from sqlalchemy.engine import Dialect
from sqlalchemy.engine.default import DefaultDialect
from sqlalchemy.types import CHAR
from sqlalchemy.types import LargeBinary
from sqlalchemy.types import TypeDecorator


# the example in the documentation of SQLAlchemy
class GUID(TypeDecorator):  # E[mypy,mypy-plugin]
    impl = CHAR
    cache_ok = True

    def load_dialect_impl(self, dialect: Dialect) -> Any:
        if dialect.name == "postgresql":
            return dialect.type_descriptor(postgresql.UUID())
        else:
            return dialect.type_descriptor(CHAR(32))

    def process_bind_param(self, value: Any, dialect: Dialect) -> Any:
        return None if value is None else uuid.UUID(str(value)).hex

    def process_result_value(
        self, value: Any, dialect: Dialect
    ) -> Optional[uuid.UUID]:
        return None if value is None else uuid.UUID(value)


def test_type_descriptor() -> None:
    dialect: Dialect = sqlite.dialect()
    assert str(GUID().compile(dialect=dialect)) == "CHAR(32)"
    assert str(GUID().compile(dialect=postgresql.dialect())) == "UUID"
    assert isinstance(dialect.type_descriptor(CHAR), CHAR)
    default = DefaultDialect()
    assert default.type_descriptor(CHAR(32)).length == 32
    assert isinstance(default.type_descriptor(CHAR), CHAR)


def test_pickle_type() -> None:
    assert isinstance(PickleType(impl=LargeBinary).impl, LargeBinary)
    assert PickleType(impl=LargeBinary(5)).impl.length == 5


if TYPE_CHECKING:
    dialect: Dialect = sqlite.dialect()
    dialect.type_descriptor("CHAR")  # E
    PickleType(impl="LargeBinary")  # E
