"""`sqlalchemy/sqlalchemy2-stubs#176`: modules that had no stub."""

import asyncio
from typing import Any
from typing import Optional
from typing import Set
from typing import TYPE_CHECKING

from sqlalchemy import column
from sqlalchemy import desc
from sqlalchemy import select
from sqlalchemy import text
from sqlalchemy.dialects import mysql
from sqlalchemy.dialects.mysql import asyncmy
from sqlalchemy.dialects.mysql import base as mysql_base
from sqlalchemy.dialects.mysql import match
from sqlalchemy.dialects.mysql.pymysql import MySQLDialect_pymysql
from sqlalchemy.dialects.sqlite import aiosqlite
from sqlalchemy.dialects.sqlite.pysqlite import SQLiteDialect_pysqlite
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import create_async_engine
from typing_extensions import assert_type


def test_aiosqlite() -> None:
    dialect = aiosqlite.dialect()
    assert_type(dialect, aiosqlite.SQLiteDialect_aiosqlite)
    pysqlite: SQLiteDialect_pysqlite = dialect
    assert pysqlite.driver == "aiosqlite"
    assert_type(dialect.is_async, bool)
    assert dialect.is_async is True
    dbapi = aiosqlite.dialect.dbapi()
    assert_type(dbapi, aiosqlite.AsyncAdapt_aiosqlite_dbapi)
    assert dbapi.paramstyle == "qmark"
    # copied from the driver
    assert issubclass(dbapi.IntegrityError, Exception)


def test_aiosqlite_connection() -> None:
    async def go() -> None:
        engine = create_async_engine("sqlite+aiosqlite://")
        async with engine.connect() as connection:
            await connection.execute(text("select 1"))
            fairy: Any = (await connection.get_raw_connection()).connection
            assert isinstance(fairy, aiosqlite.AsyncAdapt_aiosqlite_connection)
            assert_type(fairy.isolation_level, Optional[str])
            assert fairy.isolation_level == ""
            cursor = fairy.cursor()
            assert_type(cursor, aiosqlite.AsyncAdapt_aiosqlite_cursor)
            assert cursor.rowcount == -1
            assert cursor.arraysize == 1
        await engine.dispose()

    asyncio.run(go())


def test_asyncmy() -> None:
    dialect = asyncmy.dialect()
    assert_type(dialect, asyncmy.MySQLDialect_asyncmy)
    pymysql: MySQLDialect_pymysql = dialect
    assert pymysql.driver == "asyncmy"
    assert dialect.is_async is True
    assert_type(asyncmy.AsyncAdapt_asyncmy_dbapi.Binary(b"a"), bytes)
    pool: type = dialect.get_pool_class(make_url("mysql+asyncmy://"))
    assert pool.__name__ == "AsyncAdaptedQueuePool"


def test_match() -> None:
    expr = match(column("a"), column("b"), against="x")
    assert_type(expr, match)
    assert_type(expr.in_boolean_mode(), match)
    assert_type(expr.in_natural_language_mode(), match)
    assert_type(expr.with_query_expansion(), match)
    assert isinstance(expr.in_boolean_mode(), match)
    stmt = select(column("a")).where(expr.in_boolean_mode())
    stmt = stmt.order_by(desc(match(column("a"), against=column("c"))))
    sql = str(stmt.compile(dialect=mysql.dialect()))
    assert "MATCH (a, b) AGAINST (%s IN BOOLEAN MODE)" in sql


def test_reserved_words() -> None:
    assert_type(mysql_base.RESERVED_WORDS_MYSQL, Set[str])
    assert "select" in mysql_base.RESERVED_WORDS_MYSQL
    assert "select" in mysql_base.RESERVED_WORDS_MARIADB


if TYPE_CHECKING:
    aiosqlite.dialect().no_such_name  # E
    asyncmy.dialect().no_such_name  # E
    asyncmy.AsyncAdapt_asyncmy_dbapi.Binary()  # E
    match(column("a"))  # E
    match("a", against="x")  # E
    match(column("a"), against="x", boolean_mode=True)  # E
    mysql_base.RESERVED_WORDS  # E
