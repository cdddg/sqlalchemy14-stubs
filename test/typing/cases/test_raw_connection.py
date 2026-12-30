"""The connection of the driver."""

import contextlib
from typing import Any
from typing import Dict
from typing import Optional
from typing import TYPE_CHECKING

from sqlalchemy import create_engine
from sqlalchemy.pool import Pool
from sqlalchemy.pool import QueuePool
from sqlalchemy.pool.base import _ConnectionFairy
from typing_extensions import assert_type


def test_engine() -> None:
    raw = create_engine("sqlite://").raw_connection()
    assert_type(raw, _ConnectionFairy)
    assert isinstance(raw, _ConnectionFairy)
    # what comes from the driver has no type
    cursor = raw.cursor()
    assert_type(cursor, Any)
    cursor.execute("SELECT 1")
    assert cursor.fetchall() == [(1,)]
    cursor.execute("SELECT ?", (2,))
    assert cursor.fetchone() == (2,)
    cursor.close()
    raw.commit()
    raw.rollback()
    assert_type(raw.is_valid, bool)
    assert_type(raw.info, "Dict[Any, Any]")
    assert_type(raw.record_info, "Optional[Dict[Any, Any]]")
    raw.info["a"] = 1
    assert raw.is_valid
    assert raw.connection.cursor() is not None
    raw.detach()
    raw.close()


def test_connection() -> None:
    with create_engine("sqlite://").connect() as connection:
        raw = connection.connection
        assert_type(raw, _ConnectionFairy)
        assert isinstance(raw, _ConnectionFairy)
        raw.cursor().execute("SELECT 1")


def test_pool() -> None:
    engine = create_engine("sqlite://", poolclass=QueuePool)
    assert_type(engine.pool, Pool)
    assert_type(engine.pool.connect(), _ConnectionFairy)
    assert_type(engine.pool.status(), str)
    assert_type(engine.pool.recreate(), Pool)
    raw = engine.pool.connect()
    assert isinstance(raw, _ConnectionFairy)
    raw.invalidate()
    raw.close()


def test_closing() -> None:
    with contextlib.closing(
        create_engine("sqlite://").raw_connection()
    ) as raw:
        assert_type(raw, _ConnectionFairy)
        assert raw.is_valid


if TYPE_CHECKING:
    create_engine("sqlite://").raw_connection().is_valid()  # E
    # it is not a context manager
    raw = create_engine("sqlite://").raw_connection()
    with raw:  # E[mypy,mypy-plugin,pyright]
        pass
