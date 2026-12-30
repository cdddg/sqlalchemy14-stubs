"""A function for DDL.execute_if() and for the naming convention."""

from typing import Any
from typing import Dict
from typing import Optional
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import DDL
from sqlalchemy import event
from sqlalchemy import ForeignKey
from sqlalchemy import ForeignKeyConstraint
from sqlalchemy import Index
from sqlalchemy import Integer
from sqlalchemy import MetaData
from sqlalchemy import Table
from sqlalchemy.engine import Connection
from sqlalchemy.schema import AddConstraint


def all_arguments(ddl: Any, target: Any, bind: Any, **kw: Any) -> bool:
    return True


def with_state(
    ddl: DDL, table: Table, bind: Connection, state: Any, **kw: Any
) -> bool:
    return bool(state == 1)


def with_defaults(
    ddl: DDL,
    target: Table,
    connection: Optional[Connection],
    tables: Any = None,
    checkfirst: Any = None,
    **kw: Any,
) -> bool:
    return True


def test_execute_if() -> None:
    engine = create_engine("sqlite://")
    metadata = MetaData()
    table = Table("t", metadata, Column("id", Integer))
    ddl = [
        DDL("INSERT INTO t VALUES (1)").execute_if(callable_=all_arguments),
        DDL("INSERT INTO t VALUES (2)").execute_if(
            callable_=with_state, state=1
        ),
        DDL("INSERT INTO t VALUES (3)").execute_if(
            callable_=with_state, state=2
        ),
        DDL("INSERT INTO t VALUES (4)").execute_if(callable_=with_defaults),
        DDL("INSERT INTO t VALUES (5)").execute_if(
            callable_=lambda ddl, target, bind, **kw: False
        ),
        DDL("INSERT INTO t VALUES (6)").execute_if(dialect="sqlite"),
    ]
    for item in ddl:
        event.listen(table, "after_create", item)
    with engine.connect() as connection:
        metadata.create_all(connection)
        rows = connection.execute(table.select())
        assert rows.scalars().all() == [1, 2, 4, 6]


# the example in the documentation of SQLAlchemy
def fk_name(constraint: ForeignKeyConstraint, table: Table) -> str:
    return f"{table.name}_custom"


def constraint_name(metadata: MetaData) -> str:
    Table("a", metadata, Column("id", Integer, primary_key=True))
    table = Table("b", metadata, Column("a_id", ForeignKey("a.id")))
    constraint = next(iter(table.foreign_key_constraints))
    return str(AddConstraint(constraint)).split()[5]


def test_naming_convention() -> None:
    convention = {"fk_name": fk_name, "fk": "fk_%(fk_name)s"}
    metadata = MetaData(naming_convention=convention)
    assert constraint_name(metadata) == "fk_b_custom"
    metadata = MetaData(
        naming_convention={"fk_name": fk_name, "fk": "fk_%(fk_name)s"}
    )
    assert constraint_name(metadata) == "fk_b_custom"
    strings: Dict[str, str] = {"fk": "fk_%(table_name)s"}
    metadata = MetaData(naming_convention=strings)
    assert constraint_name(metadata) == "fk_b"
    metadata = MetaData(
        naming_convention={ForeignKeyConstraint: "x", Index: "ix"}
    )
    assert constraint_name(metadata) == "x"


if TYPE_CHECKING:

    def no_keywords(ddl: Any, target: Any, bind: Any) -> bool:
        ...

    DDL("x").execute_if(callable_=no_keywords)  # E
    DDL("x").execute_if(callable_=lambda ddl, target: True)  # E
    MetaData(naming_convention="ix")  # E
