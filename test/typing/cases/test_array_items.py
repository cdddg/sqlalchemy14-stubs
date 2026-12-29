"""The Python type of the items of an ARRAY."""

from decimal import Decimal
import enum
from typing import Any
from typing import List
from typing import TYPE_CHECKING

from sqlalchemy import ARRAY as GenericARRAY
from sqlalchemy import Column
from sqlalchemy import Enum
from sqlalchemy import Integer
from sqlalchemy import Numeric
from sqlalchemy import String
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.dialects.postgresql import ENUM
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import psycopg2
from sqlalchemy.dialects.postgresql import UUID
from typing_extensions import assert_type


class Color(enum.Enum):
    red = 1


def loaded(type_: Any, value: Any) -> Any:
    """The value for a program, with the number type of PostgreSQL."""
    dialect = psycopg2.dialect()
    process = type_.dialect_impl(dialect).result_processor(dialect, 1700)
    return process(value) if process else value


def test_runtime() -> None:
    assert loaded(ARRAY(Enum(Color)), "{red}") == [Color.red]
    number = loaded(ARRAY(Numeric(10, 2)), [Decimal("1.5")])[0]
    assert isinstance(number, Decimal)
    assert loaded(ARRAY(Integer, dimensions=2), [[1], [2]]) == [[1], [2]]
    assert loaded(ARRAY(Integer, as_tuple=True), [1]) == (1,)


def test_annotation() -> None:
    # nothing is known about the items without an argument
    def tags() -> ARRAY:
        return ARRAY(String)

    column: "Column[ARRAY]" = Column(ARRAY(Integer))
    assert tags().item_type.python_type is str
    assert isinstance(column.type, ARRAY)


if TYPE_CHECKING:
    flag = bool(loaded(None, None))

    class Values:
        colors = Column(ARRAY(Enum(Color)), nullable=False)
        native = Column(ARRAY(ENUM(Color)), nullable=False)
        generic = Column(GenericARRAY(Enum(Color)), nullable=False)
        prices = Column(ARRAY(Numeric(10, 2)), nullable=False)
        by_class = Column(ARRAY(Numeric), nullable=False)
        floats = Column(ARRAY(Numeric(asdecimal=False)), nullable=False)
        documents = Column(ARRAY(JSONB), nullable=False)
        keys = Column(ARRAY(UUID(as_uuid=True)), nullable=False)
        names = Column(ARRAY(String(5), dimensions=1), nullable=False)
        names_list = Column(ARRAY(String, as_tuple=False), nullable=False)
        grid = Column(ARRAY(Integer, dimensions=2), nullable=False)
        pair = Column(GenericARRAY(Integer, False, 2), nullable=False)
        fixed = Column(ARRAY(Integer, as_tuple=True), nullable=False)
        unknown = Column(ARRAY(Integer, as_tuple=flag), nullable=False)

    assert_type(Values().colors, List[Color])
    assert_type(Values().native, List[Color])
    assert_type(Values().generic, List[Color])
    assert_type(Values().prices, List[Decimal])
    assert_type(Values().by_class, List[Decimal])
    assert_type(Values().floats, List[float])
    assert_type(Values().documents[0]["x"], Any)
    assert_type(Values().keys[0].hex, str)
    assert_type(Values().names, List[str])
    assert_type(Values().names_list, List[str])
    assert_type(Values().grid[0][0], Any)
    assert_type(Values().pair[0][0], Any)
    assert_type(Values().fixed[0], Any)
    assert_type(Values().unknown[0], Any)
    Values().colors[0].upper()  # E
    Values().names[0].no_such_name  # E
    ARRAY(Integer, dimensions="2")  # E
    ARRAY(Integer, as_tuple=2)  # E
    ARRAY(int, dimensions=2)  # E
