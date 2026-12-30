"""Column types with as_mutable(), and the values of deferred() and column_property()."""

from typing import Any
from typing import Optional
from typing import Tuple
from typing import TYPE_CHECKING
from typing import Union

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import func
from sqlalchemy import Integer
from sqlalchemy import JSON
from sqlalchemy import PickleType
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.ext.mutable import MutableDict
from sqlalchemy.ext.mutable import MutableList
from sqlalchemy.ext.mutable import MutableSet
from sqlalchemy.orm import column_property
from sqlalchemy.orm import ColumnProperty
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import deferred
from sqlalchemy.orm import query_expression
from sqlalchemy.orm import Session
from sqlalchemy.types import TypeDecorator
from typing_extensions import assert_type

Base: Any = declarative_base()


class OwnType(TypeDecorator):  # E[mypy,mypy-plugin]
    impl = JSON
    cache_ok = True


class Item(Base):  # E[mypy]
    __tablename__ = "item"
    id = Column(Integer, primary_key=True)
    first = Column(String, nullable=False)
    # the plugin needs an annotation to know the class
    options = Column(MutableDict.as_mutable(JSON))  # E[mypy-plugin]
    # an annotation with the type that is given to as_mutable()
    annotated: "Column[JSON]" = Column(MutableDict.as_mutable(JSON()))
    names = Column(MutableList.as_mutable(PickleType))  # E[mypy-plugin]
    own = Column(MutableDict.as_mutable(OwnType))  # E[mypy-plugin]
    note = deferred(Column(String))
    expression = query_expression()  # E[mypy-plugin]
    code = deferred(Column(String, nullable=False), group="a")
    number = column_property(Column(Integer), active_history=True)
    title = column_property(first + "!")  # E[mypy-plugin]
    # an expression without a known type
    one = column_property(  # E[mypy-plugin]
        select(func.count(1)).scalar_subquery()
    )


def test_as_mutable() -> None:
    assert_type(MutableDict.as_mutable(JSON), JSON)
    assert_type(MutableDict.as_mutable(JSON(none_as_null=True)), JSON)
    assert_type(MutableList.as_mutable(ARRAY(Integer)), "ARRAY[int]")
    assert_type(MutableSet.as_mutable(PickleType), PickleType)
    assert_type(MutableDict.as_mutable(OwnType), OwnType)
    assert isinstance(MutableDict.as_mutable(JSON), JSON)
    assert isinstance(MutableDict.as_mutable(OwnType), OwnType)


def test_properties() -> None:
    assert_type(
        column_property(Column(Integer)), "ColumnProperty[Optional[int]]"
    )
    assert_type(
        column_property(Column(Integer, nullable=False)).copy(),
        "ColumnProperty[int]",
    )
    assert_type(deferred(Column(String)), "ColumnProperty[Optional[str]]")
    assert_type(query_expression(), "ColumnProperty[Any]")


def test_values() -> None:
    def check(item: Item) -> None:
        assert_type(item.note, Optional[str])
        assert_type(item.code, str)  # E[mypy-plugin]
        assert_type(item.number, Optional[int])
        assert_type(item.title, Union[str, Any])  # E[mypy-plugin]
        # no check for None is needed
        assert item.title.upper() == "A!"
        assert item.one + 1 == 2

    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        item = Item(first="a", code="b")
        item.options = {"a": 1}
        item.names = ["a"]
        session.add(item)
        session.commit()
        check(item)
        # the methods of the value of an attribute
        own: MutableDict = MutableDict(a=1, b=2, c=3)
        own_value: int = own.pop("a", 0)
        assert_type(own.popitem(), "Tuple[Any, Any]")
        assert own_value == 1 and own == {"b": 2}
        assert item.options is not None and item.names is not None
        assert isinstance(item.options, MutableDict)
        item.options["b"] = 2
        item.names.append("b")
        assert item in session.dirty
        session.commit()
        assert item.options == {"a": 1, "b": 2}
        assert item.names == ["a", "b"]


if TYPE_CHECKING:
    MutableDict.as_mutable(1)  # E
    Item().note.upper()  # E
    code: int = Item().code  # E
    title: int = Item().title  # E[mypy,pyright,pyrefly]
    Item().title.wrong  # E[mypy,pyright,pyrefly]
