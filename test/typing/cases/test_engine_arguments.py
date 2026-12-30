"""Arguments of the methods of an engine, a connection and a result."""

import asyncio
from typing import Any
from typing import List
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import create_mock_engine
from sqlalchemy import Enum
from sqlalchemy import event
from sqlalchemy import Index
from sqlalchemy import Integer
from sqlalchemy import MetaData
from sqlalchemy import select
from sqlalchemy import Sequence
from sqlalchemy import String
from sqlalchemy import Table
from sqlalchemy.dialects import registry
from sqlalchemy.engine import AdaptedConnection
from sqlalchemy.engine import Connection
from sqlalchemy.engine import Result
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.schema import CreateTable
from typing_extensions import assert_type

metadata = MetaData()
user = Table(
    "user",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("name", String(10)),
)


def test_driver_parameters() -> None:
    insert = "INSERT INTO user VALUES (?, ?)"
    with create_engine("sqlite://").connect() as connection:
        metadata.create_all(connection)
        connection.exec_driver_sql(insert, (1, "a"))
        connection.exec_driver_sql(insert, [(2, "b"), (3, "c")])
        named = "INSERT INTO user VALUES (:id, :name)"
        connection.exec_driver_sql(named, {"id": 4, "name": "d"})
        connection.exec_driver_sql(named, [{"id": 5, "name": "e"}])
        result = connection.exec_driver_sql("SELECT id FROM user")
        assert result.scalars().all() == [1, 2, 3, 4, 5]


def test_scalars() -> None:
    with create_engine("sqlite://").connect() as connection:
        metadata.create_all(connection)
        connection.execute(user.insert(), {"id": 1, "name": "a"})

        def result() -> Result:
            return connection.execute(select(user))

        assert result().scalars("name").all() == ["a"]
        assert result().scalars(user.c.name).all() == ["a"]
        assert result().scalars(1).all() == ["a"]


def test_asyncio() -> None:
    async def go() -> None:
        engine = create_async_engine("sqlite+aiosqlite://")

        def connect(connection: AdaptedConnection, record: Any) -> None:
            async def user_version(driver: Any) -> int:
                await driver.execute("PRAGMA user_version = 7")
                return 7

            version = connection.run_async(user_version)
            assert_type(version, int)
            assert version == 7

        event.listen(engine.sync_engine, "connect", connect)

        async with engine.connect() as connection:
            await connection.run_sync(metadata.create_all)
            result = await connection.exec_driver_sql("SELECT ?, ?", (1, "a"))
            assert result.scalars(1).all() == ["a"]
            result = await connection.exec_driver_sql("PRAGMA user_version")
            assert result.scalar() == 7
            await connection.execute(user.insert(), {"id": 1, "name": "a"})
            stream = await connection.stream(select(user))
            assert await stream.scalars("name").all() == ["a"]
        await engine.dispose()

    asyncio.run(go())


def test_mock_engine() -> None:
    statements: List[str] = []

    def dump(sql: Any, *multiparams: Any, **params: Any) -> int:
        statements.append(str(sql.compile(dialect=engine.dialect)).split()[0])
        return len(statements)

    engine = create_mock_engine("postgresql://", dump)
    metadata.create_all(engine, checkfirst=False)
    metadata.drop_all(engine)
    user.create(engine)
    user.drop(engine)
    index = Index("ix", user.c.name)
    index.create(engine)
    index.drop(engine)
    Sequence("s").create(engine)
    Sequence("s").drop(engine)
    enum = Enum("a", name="e")
    enum.create(engine)
    enum.drop(engine)
    assert statements == ["CREATE", "DROP"] * 5
    # the code after it was not checked: execute() was NoReturn
    assert engine.execute(CreateTable(user)) == 11
    if TYPE_CHECKING:
        engine.no_such_name  # E


def test_registry() -> None:
    registry.register(
        "mydialect", "sqlalchemy.dialects.sqlite.pysqlite", "dialect"
    )
    assert registry.load("mydialect").name == "sqlite"
    assert create_engine("mydialect://").dialect.name == "sqlite"


if TYPE_CHECKING:

    def check(connection: Connection, result: Result) -> None:
        connection.exec_driver_sql("SELECT ?", [1, 2])  # E
        connection.exec_driver_sql("SELECT ?", 1)  # E
        connection.exec_driver_sql("SELECT ?", ["a"])  # E
        result.scalars(1.5)  # E
        metadata.create_all("sqlite://")  # E
        registry.register("mydialect")  # E
