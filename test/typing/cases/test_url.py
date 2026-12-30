"""A URL."""

from typing import Any
from typing import Dict
from typing import Mapping
from typing import Optional
from typing import Sequence
from typing import TYPE_CHECKING
from typing import Union

from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.engine import URL
from sqlalchemy.util import immutabledict
from typing_extensions import assert_type


def test_attributes() -> None:
    url = make_url("postgresql+psycopg2://scott:tiger@localhost:5432/test?a=1")
    assert_type(url, URL)
    assert_type(url.drivername, str)
    assert_type(url.username, "Optional[str]")
    assert_type(url.password, "Optional[Union[str, object]]")
    assert_type(url.host, "Optional[str]")
    assert_type(url.port, "Optional[int]")
    assert_type(url.database, "Optional[str]")
    assert_type(url.query, "Mapping[str, Union[str, Sequence[str]]]")
    assert_type(url.normalized_query, "immutabledict[str, Any]")
    assert_type(url.get_backend_name(), str)
    assert_type(url.get_driver_name(), str)
    assert_type(url.translate_connect_args(), "Dict[str, Any]")
    assert_type(url.render_as_string(hide_password=False), str)
    assert make_url(url) is url
    assert (url.host, url.port, url.database) == ("localhost", 5432, "test")
    assert url.get_backend_name() == "postgresql"
    assert url.get_driver_name() == "psycopg2"
    assert "tiger" not in url.render_as_string()


def test_new_url() -> None:
    url = URL.create(
        "postgresql",
        username="scott",
        password="tiger",
        host="localhost",
        port=5432,
        database="test",
        query={"a": "1", "b": ("2", "3")},
    )
    assert_type(url, URL)
    assert_type(url.set(host="other", port=1, database=None), URL)
    assert_type(url.update_query_dict({"c": "4"}, append=True), URL)
    assert_type(url.update_query_pairs([("c", "4")], append=True), URL)
    assert_type(url.update_query_string("c=4", append=True), URL)
    assert_type(url.difference_update_query(["a"]), URL)
    assert url.set(host="other").host == "other"
    assert "a" not in url.difference_update_query(["a"]).query
    assert url.update_query_dict({"c": "4"}).query["c"] == "4"
    assert url.update_query_pairs([("c", "4")]).query["c"] == "4"
    assert url.update_query_string("c=4").query["c"] == "4"


def test_comparison() -> None:
    first, second = make_url("sqlite://"), make_url("sqlite:///a.db")
    assert_type(first == second, bool)
    assert_type(first != second, bool)
    assert len({first, second, make_url("sqlite://")}) == 2
    assert_type(create_engine(first).url, URL)
    assert create_engine(first).url == first


if TYPE_CHECKING:
    make_url(1)  # E
    URL.create("sqlite", port="5432")  # E
    URL.create("sqlite", host=1)  # E
    make_url("sqlite://").host = "a"  # E
    make_url("sqlite://").port.bit_length()  # E
    make_url("sqlite://").set(port="1")  # E
