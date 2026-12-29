"""The Python type of an Enum."""

import enum
from typing import List
from typing import Optional
from typing import Type
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import Enum
from sqlalchemy import Integer
from sqlalchemy import select
from sqlalchemy.dialects import mysql
from sqlalchemy.dialects import postgresql
from sqlalchemy.orm import registry
from sqlalchemy.orm import Session
from typing_extensions import assert_type

reg: registry = registry()


class Color(enum.Enum):
    red = "r"
    blue = "b"


class Size(str, enum.Enum):
    small = "s"


@reg.mapped
class Item:
    __tablename__ = "item"
    id = Column(Integer, primary_key=True)
    color = Column(Enum(Color))
    size = Column(Enum(Size, name="size"))
    word = Column(Enum("a", "b"))


def test_type() -> None:
    assert_type(Enum(Color), "Enum[Color]")
    assert_type(Enum(Color, native_enum=False), "Enum[Color]")
    assert_type(Enum("a", "b"), "Enum[str]")
    assert_type(Enum("a", name="word"), "Enum[str]")
    words = ["a", "b"]
    assert_type(Enum(*words), "Enum[str]")
    assert Enum(*words).enums == words
    assert Enum(*words).enum_class is None
    assert_type(Enum(Color).enum_class, Optional[Type[Color]])
    assert Enum(Color).enum_class is Color
    values = Enum(Color, values_callable=lambda e: [i.value for i in e])
    assert_type(values, "Enum[Color]")
    assert values.enums == ["r", "b"]


def test_dialects() -> None:
    assert_type(postgresql.ENUM(Color, name="c"), "postgresql.ENUM[Color]")
    assert_type(postgresql.ENUM("a", name="c"), "postgresql.ENUM[str]")
    assert_type(mysql.ENUM(Color), "mysql.ENUM[Color]")
    assert_type(mysql.ENUM("a", "b"), "mysql.ENUM[str]")
    assert mysql.ENUM("a", "b").enums == ["a", "b"]
    column = Column(postgresql.ENUM(Color, name="c"))
    assert_type(column, "Column[postgresql.ENUM[Color], None]")


def check_values(item: Item) -> None:
    assert_type(item.color, Optional[Color])
    assert item.color is Color.red
    assert_type(item.size, Optional[Size])
    assert item.size is Size.small
    assert_type(item.word, Optional[str])
    assert item.word == "a"


def test_values() -> None:
    engine = create_engine("sqlite://")
    reg.metadata.create_all(engine)
    with Session(engine) as session:
        item = Item()
        item.color = Color.red
        item.size = Size.small
        item.word = "a"
        session.add(item)
        session.flush()
        session.expire(item)
        check_values(item)
        # not an attribute of a class, so the plugin does not change it
        column = Column("color", Enum(Color))
        colors = session.scalars(select(column).select_from(Item)).all()
        assert_type(colors, List[Optional[Color]])
        assert colors == [Color.red]


def test_annotation() -> None:
    # without an argument every Enum is accepted
    first: "Column[Enum]" = Column(Enum(Color))
    second: "Column[Enum]" = Column(Enum("a"))
    assert isinstance(first.type, Enum) and isinstance(second.type, Enum)


if TYPE_CHECKING:
    Enum(1)  # E
    Enum(["a", "b"])  # E
    Item().color.no_such_name  # E
    name: str = Item().color  # E
