"""Python type of a value of an ARRAY."""

from typing import Any
from typing import List
from typing import Optional
from typing import TYPE_CHECKING

from sqlalchemy import ARRAY
from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import MetaData
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy import Table
from sqlalchemy.dialects import postgresql
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import registry
from sqlalchemy.sql.type_api import TypeEngine
from typing_extensions import assert_type

reg: registry = registry()


@reg.mapped
class Post:
    __table__ = Table(
        "post",
        MetaData(),
        Column("id", Integer, primary_key=True),
        Column("tags", ARRAY(String)),
    )
    id: Mapped[int]
    tags: Mapped[Optional[List[str]]]


def test_item_class() -> None:
    type_ = ARRAY(String)
    assert_type(type_, "ARRAY[str]")
    assert_type(type_.item_type, "TypeEngine[str]")
    assert isinstance(type_.item_type, String)


def test_item_instance() -> None:
    assert_type(ARRAY(Integer()), "ARRAY[int]")
    assert_type(ARRAY(String(50), dimensions=1), "ARRAY[str]")
    assert ARRAY(String(50), dimensions=1).dimensions == 1


def test_value() -> None:
    def first(type_: "TypeEngine[List[str]]") -> str:
        return type(type_).__name__

    assert first(ARRAY(String)) == "ARRAY"
    assert ARRAY(String).python_type is list


def test_column() -> None:
    named = Column("tags", ARRAY(String))
    assert_type(named, "Column[ARRAY[str], None]")
    assert_type(Column(ARRAY(Integer)), "Column[ARRAY[int], None]")
    assert isinstance(named.type, ARRAY)


def test_mapped() -> None:
    def tags(post: Post) -> List[str]:
        assert_type(post.tags, Optional[List[str]])
        return post.tags or []

    post = Post()
    assert tags(post) == []
    post.tags = ["a"]
    assert tags(post) == ["a"]
    assert "post.tags" in str(select(Post.tags))


def test_postgresql() -> None:
    type_: TypeEngine[List[Any]] = postgresql.ARRAY(String)
    assert isinstance(type_, ARRAY)


if TYPE_CHECKING:
    ARRAY()  # E
    ARRAY(str)  # E
    ARRAY("a")  # E
    ARRAY(String, no_such=1)  # E
    wrong_item: TypeEngine[List[int]] = ARRAY(String)  # E
