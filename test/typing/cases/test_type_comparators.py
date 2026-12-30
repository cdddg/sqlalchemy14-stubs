"""The comparators of JSON, ARRAY and HSTORE, which a subclass can use."""

from typing import Any
from typing import TYPE_CHECKING

from sqlalchemy import Boolean
from sqlalchemy import Column
from sqlalchemy import Float
from sqlalchemy import Integer
from sqlalchemy import JSON
from sqlalchemy import Numeric
from sqlalchemy import String
from sqlalchemy.dialects import postgresql
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.dialects.postgresql import array_agg
from sqlalchemy.dialects.postgresql import HSTORE
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import ColumnElement
from sqlalchemy.sql import functions
from sqlalchemy.types import Text
from typing_extensions import assert_type

DATA = Column("data", postgresql.JSON)
DATA_B = Column("data_b", JSONB)
OPTIONS = Column("options", HSTORE)
TAGS = Column("tags", ARRAY(String))
KEYS = postgresql.array(["a"])


def test_json() -> None:
    comparator: JSON.Comparator = JSON.Comparator(DATA["a"])
    assert_type(comparator.as_boolean(), "ColumnElement[Boolean]")
    assert_type(comparator.as_string(), "ColumnElement[String]")
    assert_type(comparator.as_integer(), "ColumnElement[Integer]")
    assert_type(comparator.as_float(), "ColumnElement[Float]")
    assert_type(comparator.as_numeric(10, 2), "ColumnElement[Numeric]")
    assert_type(comparator.as_json(), "ColumnElement[JSON]")
    assert isinstance(comparator.as_integer().type, Integer)


def test_postgresql_json() -> None:
    comparator: postgresql.JSON.Comparator = postgresql.JSON.Comparator(
        DATA["a"]
    )
    assert_type(comparator.astext, "ColumnElement[Text]")
    assert isinstance(comparator.astext.type, Text)


def test_jsonb() -> None:
    comparator: JSONB.Comparator = JSONB.Comparator(DATA_B)
    assert_type(comparator.has_key("a"), "ColumnElement[Boolean]")
    assert_type(comparator.has_all(KEYS), "ColumnElement[Boolean]")
    assert_type(comparator.has_any(KEYS), "ColumnElement[Boolean]")
    assert_type(comparator.contains({"a": 1}), "ColumnElement[Boolean]")
    assert_type(comparator.contained_by({"a": 1}), "ColumnElement[Boolean]")
    assert isinstance(comparator.has_key("a").type, Boolean)


def test_hstore() -> None:
    comparator: HSTORE.Comparator = HSTORE.Comparator(OPTIONS)
    assert_type(comparator.has_key("a"), "ColumnElement[Boolean]")
    assert_type(comparator.has_all(KEYS), "ColumnElement[Boolean]")
    assert_type(comparator.has_any(KEYS), "ColumnElement[Boolean]")
    assert_type(comparator.contains({"a": "b"}), "ColumnElement[Boolean]")
    assert_type(comparator.contained_by({"a": "b"}), "ColumnElement[Boolean]")
    assert_type(comparator.defined("a"), "ColumnElement[Boolean]")
    assert_type(comparator.delete("a"), "ColumnElement[HSTORE]")
    assert_type(comparator.slice(KEYS), "ColumnElement[HSTORE]")
    assert_type(comparator.keys(), "ColumnElement[Any]")
    assert_type(comparator.vals(), "ColumnElement[Any]")
    assert_type(comparator.array(), "ColumnElement[Any]")
    assert_type(comparator.matrix(), "ColumnElement[Any]")
    assert isinstance(comparator.has_key("a").type, Boolean)
    assert isinstance(comparator.defined("a").type, Boolean)
    assert isinstance(comparator.delete("a").type, HSTORE)
    assert isinstance(comparator.slice(KEYS).type, HSTORE)


def test_array() -> None:
    comparator: ARRAY.Comparator = ARRAY.Comparator(TAGS)
    assert_type(comparator.contains(["a"]), "ColumnElement[Boolean]")
    assert_type(comparator.contained_by(["a"]), "ColumnElement[Boolean]")
    assert_type(comparator.overlap(["a"]), "ColumnElement[Boolean]")
    assert_type(postgresql.All("a", TAGS), "ColumnElement[Boolean]")
    assert_type(array_agg(TAGS), "functions.array_agg[Any]")
    assert isinstance(comparator.overlap(["a"]).type, Boolean)
    assert "array_agg" in str(array_agg(TAGS))


def test_column() -> None:
    if TYPE_CHECKING:
        assert_type(DATA_B.has_all(KEYS), "ColumnElement[Boolean]")
        assert_type(DATA_B.has_any(KEYS), "ColumnElement[Boolean]")
        assert_type(DATA_B.contained_by({"a": 1}), "ColumnElement[Boolean]")
        assert_type(TAGS.any("a"), "ColumnElement[Boolean]")
        assert_type(TAGS.all("a"), "ColumnElement[Boolean]")
