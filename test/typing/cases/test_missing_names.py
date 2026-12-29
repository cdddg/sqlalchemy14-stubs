"""Public names that the stubs did not have."""

import asyncio
from typing import Any
from typing import Optional
from typing import TYPE_CHECKING
import warnings

from sqlalchemy import CheckConstraint
from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import Integer
from sqlalchemy import MetaData
from sqlalchemy import String
from sqlalchemy import Table
from sqlalchemy.dialects.postgresql import MACADDR8
from sqlalchemy.dialects.postgresql import psycopg2
from sqlalchemy.exc import Base20DeprecationWarning
from sqlalchemy.exc import LegacyAPIWarning
from sqlalchemy.exc import MovedIn20Warning
from sqlalchemy.exc import RemovedIn20Warning
from sqlalchemy.exc import SADeprecationWarning
from sqlalchemy.ext.asyncio import async_engine_from_config
from sqlalchemy.ext.asyncio import AsyncEngine
from sqlalchemy.ext.orderinglist import count_from_0
from sqlalchemy.ext.orderinglist import count_from_1
from sqlalchemy.ext.orderinglist import count_from_n_factory
from sqlalchemy.ext.orderinglist import ordering_list
from sqlalchemy.schema import conv
from sqlalchemy.schema import CreateTable
from sqlalchemy.types import ExternalType
from sqlalchemy.types import TypeDecorator
from sqlalchemy.types import UserDefinedType
from typing_extensions import assert_type


class Upper(TypeDecorator[str]):
    impl = String
    cache_ok = True


class Point(UserDefinedType[str]):
    cache_ok = True

    def get_col_spec(self, **kw: Any) -> str:
        return "POINT"


def test_async_engine_from_config() -> None:
    config = {"db.url": "sqlite+aiosqlite://", "db.echo": "false"}
    engine = async_engine_from_config(config, prefix="db.")
    assert_type(engine, AsyncEngine)
    assert engine.url.drivername == "sqlite+aiosqlite"
    default = async_engine_from_config(
        {"sqlalchemy.url": "sqlite+aiosqlite://"}, pool_pre_ping=True
    )
    assert isinstance(default, AsyncEngine)

    async def go() -> None:
        async with engine.connect() as connection:
            assert not connection.closed
        await engine.dispose()

    asyncio.run(go())


def test_external_type() -> None:
    def can_cache(type_: ExternalType) -> Optional[bool]:
        return type_.cache_ok

    assert can_cache(Upper()) is True
    assert can_cache(Point()) is True
    assert issubclass(TypeDecorator, ExternalType)
    assert issubclass(UserDefinedType, ExternalType)
    assert not issubclass(String, ExternalType)
    # the value of the type is still known
    assert_type(Column(Upper), "Column[Upper, None]")
    assert_type(Column(Point()), "Column[Point, None]")


def test_macaddr8() -> None:
    column = Column("address", MACADDR8)
    assert_type(column, "Column[MACADDR8, None]")
    table = Table("device", MetaData(), column)
    ddl = str(CreateTable(table).compile(dialect=psycopg2.dialect()))
    assert "address MACADDR8" in ddl


def test_conv() -> None:
    metadata = MetaData(naming_convention={"ck": "ck_%(constraint_name)s"})
    kept = CheckConstraint("id > 0", name=conv("positive"))
    changed = CheckConstraint("id > 1", name="large")
    table = Table("item", metadata, Column("id", Integer), kept, changed)
    ddl = str(CreateTable(table))
    assert "CONSTRAINT positive CHECK" in ddl
    assert "CONSTRAINT ck_large CHECK" in ddl
    name: str = conv("positive")
    assert name == "positive"


def test_warnings() -> None:
    for item in (LegacyAPIWarning, RemovedIn20Warning, MovedIn20Warning):
        assert issubclass(item, Base20DeprecationWarning)
    assert issubclass(Base20DeprecationWarning, SADeprecationWarning)
    with warnings.catch_warnings():
        warnings.simplefilter("error", category=LegacyAPIWarning)
        create_engine("sqlite://").dispose()


def test_ordering_functions() -> None:
    assert_type(count_from_0(2, []), int)
    assert (count_from_0(2, []), count_from_1(2, [])) == (2, 3)
    assert count_from_n_factory(10)(2, []) == 12
    for function in (count_from_0, count_from_1, count_from_n_factory(10)):
        assert callable(ordering_list("position", ordering_func=function))


if TYPE_CHECKING:
    async_engine_from_config("sqlite+aiosqlite://")  # E
    async_engine_from_config({}, prefix=1)  # E
    count_from_1("a", [])  # E
    count_from_n_factory("a")  # E
    external: ExternalType = String()  # E
