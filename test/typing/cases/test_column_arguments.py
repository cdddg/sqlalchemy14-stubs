"""The arguments of Column() and of the types."""

from typing import TYPE_CHECKING

from sqlalchemy import Boolean
from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import DateTime
from sqlalchemy import Enum
from sqlalchemy import FetchedValue
from sqlalchemy import Float
from sqlalchemy import ForeignKey
from sqlalchemy import inspect
from sqlalchemy import Integer
from sqlalchemy import Interval
from sqlalchemy import JSON
from sqlalchemy import LargeBinary
from sqlalchemy import MetaData
from sqlalchemy import Numeric
from sqlalchemy import PickleType
from sqlalchemy import String
from sqlalchemy import Table
from sqlalchemy import text
from sqlalchemy import Time
from sqlalchemy import Unicode
from sqlalchemy.pool import StaticPool
from typing_extensions import assert_type
from typing_extensions import Never


def test_column() -> None:
    column = Column(
        "a",
        Integer,
        ForeignKey(
            "b.id", onupdate="CASCADE", deferrable=True, use_alter=True
        ),
        primary_key=True,
        autoincrement=False,
        nullable=False,
        comment="a",
        doc="b",
        key="c",
        index=True,
        unique=True,
        info={"d": 1},
        quote=True,
        system=False,
        default=1,
        onupdate=lambda: 2,
        server_default=text("1"),
        server_onupdate=FetchedValue(),
    )
    assert_type(column, "Column[Integer, Never]")
    assert (column.name, column.key) == ("a", "c")
    assert (column.comment, column.doc, column.info) == ("a", "b", {"d": 1})
    without_name = Column(
        String(10),
        primary_key=False,
        nullable=True,
        comment="a",
        doc="b",
        key="c",
        index=False,
        unique=False,
        info={},
        server_default="a",
        autoincrement="auto",
    )
    assert_type(without_name, "Column[String, None]")
    assert without_name.name is None


def test_types() -> None:
    metadata = MetaData()
    table = Table(
        "a",
        metadata,
        Column("a", String(length=5, collation="NOCASE")),
        Column("b", Unicode(length=5)),
        Column("c", Numeric(precision=5, scale=2, asdecimal=False)),
        Column(
            "d", Float(precision=5, asdecimal=True, decimal_return_scale=2)
        ),
        Column("e", DateTime(timezone=True)),
        Column("f", Time(timezone=True)),
        Column("g", Boolean(create_constraint=True, name="h")),
        Column("h", Enum("a", name="i", native_enum=False, length=5)),
        Column(
            "i", Interval(native=False, second_precision=1, day_precision=1)
        ),
        Column("j", LargeBinary(length=5)),
        Column("k", PickleType(protocol=2)),
        Column("l", JSON(none_as_null=True)),
    )
    engine = create_engine("sqlite://", poolclass=StaticPool)
    table.create(engine, checkfirst=False)
    assert inspect(engine).has_table("a")
    table.drop(engine, checkfirst=False)
    assert not inspect(engine).has_table("a")


if TYPE_CHECKING:
    Column("a", Integer, primary_key="yes")  # E
    Column("a", Integer, nullable=1)  # E
    Column("a", Integer, index="ix")  # E
    Column("a", Integer, comment=1)  # E
    Column("a", Integer, info=[])  # E
    ForeignKey("a.id", onupdate=1)  # E
    ForeignKey("a.id", ondelete=1)  # E
    String(collation=1)  # E
    DateTime(timezone="UTC")  # E
    Boolean(create_constraint="a")  # E
