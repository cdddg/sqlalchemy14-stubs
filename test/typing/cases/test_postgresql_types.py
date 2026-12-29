"""The Python types of ARRAY, UUID and HSTORE of PostgreSQL."""

from typing import Any
from typing import Dict
from typing import List
from typing import Optional
from typing import TYPE_CHECKING
import uuid

from sqlalchemy import ARRAY as GenericARRAY
from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.dialects.postgresql import HSTORE
from sqlalchemy.dialects.postgresql import psycopg2
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import registry
from typing_extensions import assert_type
from typing_extensions import Never

reg: registry = registry()


@reg.mapped
class Item:
    __tablename__ = "item"
    id = Column(Integer, primary_key=True)
    tags = Column(ARRAY(String))
    options = Column(HSTORE)


def test_array() -> None:
    type_ = ARRAY(String)
    assert_type(type_, "ARRAY[str]")
    assert_type(ARRAY(Integer(), dimensions=1), "ARRAY[int]")
    assert_type(Column(ARRAY(String)), "Column[ARRAY[str], None]")
    generic: "GenericARRAY[str]" = type_
    assert generic.python_type is list
    assert ARRAY(Integer, dimensions=2, zero_indexes=True).dimensions == 2


def test_uuid() -> None:
    dialect = psycopg2.dialect()
    objects = UUID(as_uuid=True)
    assert_type(objects, "UUID[uuid.UUID]")
    to_object = objects.result_processor(dialect, None)
    assert isinstance(to_object("5" * 32), uuid.UUID)
    strings = UUID()
    assert_type(strings, "UUID[str]")
    assert strings.result_processor(dialect, None) is None
    assert_type(UUID(as_uuid=False), "UUID[str]")
    flag = bool(dialect)
    assert_type(UUID(as_uuid=flag), "UUID[Any]")
    assert_type(
        Column(UUID(as_uuid=True), primary_key=True),
        "Column[UUID[uuid.UUID], Never]",
    )


def test_uuid_annotation() -> None:
    # like at runtime, UUID without an argument is str
    column: "Column[UUID]" = Column(UUID)
    assert not column.type.as_uuid
    objects: "Column[UUID[uuid.UUID]]" = Column(UUID(as_uuid=True))
    assert objects.type.as_uuid


def check_values(item: Item) -> None:
    # the mypy plugin does not know the arguments of ARRAY
    assert_type(item.tags, Optional[List[str]])  # E[mypy-plugin]
    assert_type(item.options, Optional[Dict[str, Optional[str]]])
    assert item.tags == ["a"]


def test_values() -> None:
    item = Item()
    item.tags = ["a"]
    item.options = {"a": "1", "b": None}
    check_values(item)
    process = HSTORE().result_processor(psycopg2.dialect(), None)
    assert process('"a"=>"1", "b"=>NULL') == {"a": "1", "b": None}


if TYPE_CHECKING:

    class Values:
        key = Column(UUID(as_uuid=True), nullable=False)
        text = Column(UUID(), nullable=False)
        by_class = Column(UUID, nullable=False)

    assert_type(Values().key, uuid.UUID)
    assert_type(Values().text, str)
    # Any with new versions of mypy
    by_class: str = Values().by_class
    number: int = Values().key  # E
    column: "Column[UUID]" = Column(UUID(as_uuid=True))  # E
    ARRAY(str)  # E
    ARRAY(String, dimensions="1")  # E
    UUID(as_uuid=1)  # E
    HSTORE(1, 2)  # E
