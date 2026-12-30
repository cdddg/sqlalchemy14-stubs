"""The operators of JSON, HSTORE and ARRAY."""

from typing import Any
from typing import TYPE_CHECKING

from sqlalchemy import and_
from sqlalchemy import Boolean
from sqlalchemy import Column
from sqlalchemy import Float
from sqlalchemy import Integer
from sqlalchemy import JSON
from sqlalchemy import Numeric
from sqlalchemy import String
from sqlalchemy.dialects import postgresql
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.dialects.postgresql import HSTORE
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import declarative_base
from sqlalchemy.sql import ColumnElement
from sqlalchemy.sql import operators
from sqlalchemy.types import Text
from sqlalchemy.types import TypeDecorator
from typing_extensions import assert_type

Base: Any = declarative_base()


class Tags(TypeDecorator):  # E[mypy,mypy-plugin]
    impl = ARRAY(String)
    cache_ok = True


class Item(Base):  # E[mypy]
    __tablename__ = "item"
    id = Column(Integer, primary_key=True)
    data = Column(JSON)
    jsonb = Column(JSONB)
    options = Column(HSTORE)
    tags = Column(ARRAY(String))
    own_tags = Column(Tags)


TAGS = Column("tags", ARRAY(String))


def sql(expression: "ColumnElement[Any]") -> str:
    return str(expression.compile(dialect=postgresql.dialect()))


def test_json() -> None:
    if TYPE_CHECKING:
        value = Item.data["a"]
        assert_type(value.as_string(), "ColumnElement[String]")
        assert_type(value.as_integer(), "ColumnElement[Integer]")
        assert_type(value.as_float(), "ColumnElement[Float]")
        assert_type(value.as_boolean(), "ColumnElement[Boolean]")
        assert_type(value.as_json(), "ColumnElement[JSON]")
        assert_type(value.as_numeric(10, 2), "ColumnElement[Numeric]")
    assert isinstance(Item.data["a"].as_string().type, String)
    assert isinstance(Item.data["a"].as_integer().type, Integer)
    assert isinstance(Item.data["a"].as_float().type, Float)
    assert isinstance(Item.data["a"].as_boolean().type, Boolean)
    assert isinstance(Item.data["a"].as_json().type, JSON)
    assert isinstance(Item.data["a"].as_numeric(10, 2).type, Numeric)
    assert "->>" in sql(Item.data["a"].as_string().like("a%"))
    assert "#>>" in sql(Item.data[("a", "b")].as_integer() > 1)


def test_jsonb() -> None:
    if TYPE_CHECKING:
        assert_type(Item.jsonb["a"].astext, "ColumnElement[Text]")
        has_key = Item.jsonb.has_key("a")
        assert_type(has_key, "ColumnElement[Boolean]")  # E[mypy-plugin]
    assert isinstance(Item.jsonb["a"].astext.type, Text)
    keys = postgresql.array(["a", "b"])
    conditions = [Item.id > 1]
    conditions.append(Item.jsonb["a"].astext == "b")
    conditions.append(Item.jsonb["a"].astext.cast(Integer) == 1)
    conditions.append(Item.jsonb.has_key("a"))
    conditions.append(Item.jsonb.has_any(keys))
    conditions.append(Item.jsonb.has_all(keys))
    conditions.append(Item.jsonb.contains({"a": 1}))
    conditions.append(Item.jsonb.contained_by({"a": 1}))
    assert all(isinstance(condition.type, Boolean) for condition in conditions)
    text_ = sql(and_(*conditions))
    assert all(name in text_ for name in ("->>", "?|", "?&", "@>", "<@"))


def test_hstore() -> None:
    conditions = [Item.options.has_key("a")]
    conditions.append(Item.options.has_all(postgresql.array(["a"])))
    conditions.append(Item.options.contained_by({"a": "b"}))
    assert all(isinstance(condition.type, Boolean) for condition in conditions)


def test_array() -> None:
    if TYPE_CHECKING:
        overlap = Item.tags.overlap(["a"])
        assert_type(overlap, "ColumnElement[Boolean]")  # E[mypy-plugin]
        assert_type(postgresql.Any("a", TAGS), "ColumnElement[Boolean]")
    conditions = [Item.tags.overlap(["a"])]
    conditions.append(Item.tags.contains(["a"]))
    conditions.append(Item.tags.contained_by(["a"]))
    assert all(isinstance(condition.type, Boolean) for condition in conditions)
    conditions.append(Item.tags.any("a"))
    conditions.append(Item.tags.all("a", operator=operators.ne))
    conditions.append(postgresql.Any("a", TAGS))
    conditions.append(postgresql.All("a", TAGS))
    text_ = sql(and_(*conditions))
    assert all(name in text_ for name in ("&&", "@>", "<@", "ANY", "!= ALL"))


def test_type_decorator() -> None:
    # has the operators of ARRAY as well
    conditions = [Item.own_tags.overlap(["a"]), Item.own_tags.any("a")]
    assert "&&" in sql(and_(*conditions))


if TYPE_CHECKING:
    as_text: int = Item.jsonb["a"].astext  # E
    has_key: str = Item.jsonb.has_key("a")  # E[mypy,pyright,pyrefly]
    overlap: str = Item.tags.overlap(["a"])  # E[mypy,pyright,pyrefly]
    Item.data["a"].as_numeric()  # E
