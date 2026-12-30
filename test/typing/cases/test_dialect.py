"""The default dialect of every database, it is used to compile a statement."""

from typing import TYPE_CHECKING

from sqlalchemy import ARRAY
from sqlalchemy import column
from sqlalchemy import create_engine
from sqlalchemy import Integer
from sqlalchemy import select
from sqlalchemy.dialects import firebird
from sqlalchemy.dialects import mssql
from sqlalchemy.dialects import mysql
from sqlalchemy.dialects import oracle
from sqlalchemy.dialects import postgresql
from sqlalchemy.dialects import sqlite
from sqlalchemy.dialects import sybase
from sqlalchemy.dialects.firebird.fdb import FBDialect_fdb
from sqlalchemy.dialects.mssql.pyodbc import MSDialect_pyodbc
from sqlalchemy.dialects.mysql.mysqldb import MySQLDialect_mysqldb
from sqlalchemy.dialects.oracle.cx_oracle import OracleDialect_cx_oracle
from sqlalchemy.dialects.postgresql.psycopg2 import PGDialect_psycopg2
from sqlalchemy.dialects.sqlite.pysqlite import SQLiteDialect_pysqlite
from sqlalchemy.dialects.sybase.pyodbc import SybaseDialect_pyodbc
from sqlalchemy.engine import Dialect
from sqlalchemy.pool import StaticPool
from typing_extensions import assert_type


def compiled(dialect: Dialect) -> str:
    statement = select(column("a")).limit(1)
    return str(statement.compile(dialect=dialect))


def test_dialect() -> None:
    assert_type(firebird.dialect(), FBDialect_fdb)
    assert_type(mssql.dialect(), MSDialect_pyodbc)
    assert_type(mysql.dialect(), MySQLDialect_mysqldb)
    assert_type(oracle.dialect(), OracleDialect_cx_oracle)
    assert_type(postgresql.dialect(), PGDialect_psycopg2)
    assert_type(sqlite.dialect(), SQLiteDialect_pysqlite)
    assert_type(sybase.dialect(), SybaseDialect_pyodbc)
    assert firebird.dialect is FBDialect_fdb
    assert mssql.dialect is MSDialect_pyodbc
    assert mysql.dialect is MySQLDialect_mysqldb
    assert oracle.dialect is OracleDialect_cx_oracle
    assert postgresql.dialect is PGDialect_psycopg2
    assert sqlite.dialect is SQLiteDialect_pysqlite
    assert sybase.dialect is SybaseDialect_pyodbc


def test_has_schema() -> None:
    engine = create_engine("sqlite://", poolclass=StaticPool)

    def check(dialect: Dialect) -> None:
        with engine.connect() as connection:
            assert_type(dialect.has_schema(connection, "a"), bool)
            assert dialect.has_schema(connection, "a")
        assert not dialect.has_schema(engine, "b")

    # the statement of PostgreSQL, with a table that has the same name
    engine.execute("create table pg_namespace (nspname varchar)")
    engine.execute("insert into pg_namespace values ('a')")
    check(postgresql.dialect())


def test_compile() -> None:
    assert "LIMIT %(param_1)s" in compiled(postgresql.dialect())
    assert "LIMIT %s" in compiled(mysql.dialect())
    assert "LIMIT ?" in compiled(sqlite.dialect())
    assert "SELECT TOP" in compiled(mssql.dialect())
    assert "ROWNUM" in compiled(oracle.dialect())


def test_options() -> None:
    named = postgresql.dialect(paramstyle="named")
    assert "LIMIT :param_1" in compiled(named)
    literal = select(column("a") == "b").compile(
        dialect=postgresql.dialect(), compile_kwargs={"literal_binds": True}
    )
    assert "a = 'b'" in str(literal)


def test_function_any() -> None:
    # postgresql.Any is a function, it is not the type
    expression = postgresql.Any(1, column("a", ARRAY(Integer)))
    assert "ANY (a)" in str(expression.compile(dialect=postgresql.dialect()))


if TYPE_CHECKING:
    compiled(postgresql.dialect)  # E
    postgresql.dialect().no_such_method()  # E

    def rejected(dialect: Dialect) -> None:
        dialect.has_schema("a")  # E
        dialect.has_schema(create_engine("sqlite://"))  # E
