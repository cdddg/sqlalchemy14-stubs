"""The arguments of create_engine()."""

import json
import sqlite3
from typing import Any
from typing import TYPE_CHECKING

import pytest
from sqlalchemy import create_engine
from sqlalchemy import JSON
from sqlalchemy import literal
from sqlalchemy import select
from sqlalchemy.engine import Engine
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError
from sqlalchemy.future import Engine as FutureEngine
from sqlalchemy.pool import QueuePool
from sqlalchemy.pool import StaticPool
from typing_extensions import assert_type


def connect() -> sqlite3.Connection:
    return sqlite3.connect(":memory:")


def test_engine() -> None:
    engine = create_engine(
        "sqlite://",
        connect_args={"timeout": 5},
        echo="debug",
        echo_pool=True,
        enable_from_linting=False,
        encoding="utf-8",
        execution_options={"a": 1},
        hide_parameters=True,
        implicit_returning=False,
        isolation_level="SERIALIZABLE",
        label_length=20,
        logging_name="a",
        max_identifier_length=100,
        paramstyle="named",
        plugins=[],
        query_cache_size=100,
    )
    assert_type(engine, Engine)
    assert engine.logging_name == "a" and engine.hide_parameters
    assert engine.get_execution_options()["a"] == 1


def test_pool() -> None:
    engine = create_engine(
        make_url("sqlite://"),
        creator=connect,
        poolclass=QueuePool,
        pool_size=1,
        max_overflow=2,
        pool_timeout=0.5,
        pool_recycle=60,
        pool_pre_ping=True,
        pool_reset_on_return="rollback",
        pool_use_lifo=True,
        pool_logging_name="a",
    )
    assert isinstance(engine.pool, QueuePool)
    with engine.connect() as connection:
        assert connection.scalar(select(literal(1))) == 1
    pool = StaticPool(connect)
    assert create_engine("sqlite://", pool=pool).pool is pool


def test_reset_on_return() -> None:
    create_engine("sqlite://", pool_reset_on_return="commit")
    create_engine("sqlite://", pool_reset_on_return="none")
    create_engine("sqlite://", pool_reset_on_return=None)
    create_engine("sqlite://", pool_reset_on_return=False)
    StaticPool(connect, reset_on_return=None)
    QueuePool(connect, reset_on_return="rollback")
    with pytest.raises(ArgumentError):
        create_engine("sqlite://", pool_reset_on_return="other")  # E


def test_isolation_level() -> None:
    def level_of(engine: Engine) -> Any:
        with engine.connect() as connection:
            return connection.get_isolation_level()

    engine = create_engine("sqlite://", isolation_level="READ UNCOMMITTED")
    assert level_of(engine) == "READ UNCOMMITTED"
    # only for SQL Server
    with pytest.raises(ArgumentError):
        level_of(create_engine("sqlite://", isolation_level="SNAPSHOT"))


def test_json() -> None:
    engine = create_engine(
        "sqlite://", json_serializer=json.dumps, json_deserializer=json.loads
    )
    with engine.connect() as connection:
        assert connection.scalar(select(literal({"a": 1}, JSON))) == {"a": 1}


def test_future() -> None:
    engine = create_engine("sqlite://", future=True)
    assert_type(engine, FutureEngine)
    assert isinstance(engine, FutureEngine)


if TYPE_CHECKING:
    create_engine("sqlite://", pool_size="5")  # E
    create_engine("sqlite://", pool_recycle="5")  # E
    create_engine("sqlite://", pool_pre_ping="yes")  # E
    create_engine("sqlite://", isolation_level="serializable")  # E
    create_engine("sqlite://", echo="yes")  # E
    create_engine("sqlite://", paramstyle="a")  # E
    create_engine("sqlite://", future=True, isolation_level="a")  # E
    create_engine("sqlite://", connect_args=["a"])  # E
    create_engine("sqlite://", isolation_level=1)  # E
    create_engine("sqlite://", poolclass=int)  # E
    create_engine("sqlite://", max_overflow="5")  # E
    create_engine(1)  # E
