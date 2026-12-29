"""`sqlalchemy/sqlalchemy2-stubs#170`: a Column of a declarative model.

A value can be None, unless the column is a primary key or not nullable.

The mypy plugin replaces the type of these attributes with Mapped.  Every value
is then Optional, and a ForeignKey without a type is an error.  These lines are
marked.
"""

from datetime import datetime
from decimal import Decimal
import enum
from typing import Any
from typing import Dict
from typing import List
from typing import Optional
from typing import TYPE_CHECKING
from typing import Union

from sqlalchemy import ARRAY
from sqlalchemy import Boolean
from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import DateTime
from sqlalchemy import Enum
from sqlalchemy import Float
from sqlalchemy import ForeignKey
from sqlalchemy import Integer
from sqlalchemy import JSON
from sqlalchemy import MetaData
from sqlalchemy import Numeric
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy import Table
from sqlalchemy.orm import registry
from sqlalchemy.orm import Session
from sqlalchemy.types import NullType
from sqlalchemy.types import TypeDecorator
from typing_extensions import assert_type
from typing_extensions import Never

reg: registry = registry()


class Color(enum.Enum):
    red = 1


class Upper(TypeDecorator[str]):
    impl = String
    cache_ok = True

    def process_bind_param(self, value: Any, dialect: Any) -> Any:
        return value and value.upper()


class WithId:
    id = Column(Integer, primary_key=True)


@reg.mapped
class User(WithId):
    __tablename__ = "user"

    name = Column("user_name", String(30), nullable=False)
    login = Column(String, nullable=False, unique=True)
    nickname = Column(String, nullable=True)
    active = Column(Boolean, default=True)
    created = Column(DateTime)
    score = Column(Float)
    amount = Column(Numeric)
    code = Column(Upper)
    data = Column(JSON)
    color = Column(Enum(Color))
    # the type is only known when the program runs
    parent_id = Column(ForeignKey("user.id"))  # E[mypy-plugin]


@reg.mapped
class Admin(User):
    __tablename__ = "admin"
    admin_id = Column(ForeignKey(User.id), primary_key=True)  # E[mypy-plugin]
    level = Column(Integer)


@reg.mapped
class Tagged:
    __tablename__ = "tagged"
    id = Column(Integer, primary_key=True)
    tags = Column(ARRAY(String))


def test_not_nullable() -> None:
    def check(user: User) -> None:
        assert_type(user.id, int)  # E[mypy-plugin]
        assert_type(user.name, str)  # E[mypy-plugin]
        assert_type(user.login, str)  # E[mypy-plugin]

    check(User())


def test_nullable() -> None:
    def check(user: User) -> None:
        assert_type(user.active, Optional[bool])
        assert_type(user.nickname, Optional[str])
        assert_type(user.created, Optional[datetime])
        assert_type(user.score, Optional[float])
        assert_type(user.amount, Union[float, Decimal, None])
        assert_type(user.code, Optional[str])

    user = User()
    assert user.nickname is None
    check(user)


def test_check_for_none() -> None:
    def upper(user: User) -> str:
        if user.nickname is not None:
            return user.nickname.upper()
        return user.nickname or "-"

    user = User()
    assert upper(user) == "-"
    user.nickname = "a"
    assert upper(user) == "A"


def test_check_for_none_after_a_write() -> None:
    def rename(user: User, nickname: Optional[str]) -> str:
        user.nickname = nickname
        if user.nickname is None:
            return "-"
        return user.nickname.upper()

    def count(admin: Admin) -> int:
        admin.level = 1
        # Pyrefly does not remember the type of the value of a descriptor
        admin.level += 1  # E[pyrefly]
        return admin.level + 1  # E[pyrefly]

    assert rename(User(), "a") == "A"
    assert rename(User(), None) == "-"
    assert count(Admin()) == 3


def test_unknown_values() -> None:
    user = User()
    user.data = {"a": [1]}
    assert user.data and user.data["a"][0] == 1
    user.color = Color.red
    assert user.color and user.color.name == "red"
    user.parent_id = 5
    assert user.parent_id and user.parent_id + 1 == 6


def test_inherited() -> None:
    def check(admin: Admin) -> None:
        assert_type(admin.id, int)  # E[mypy-plugin]
        assert_type(admin.name, str)  # E[mypy-plugin]
        assert_type(admin.level, Optional[int])

    check(Admin())


def test_array() -> None:
    def check(tagged: Tagged) -> None:
        assert_type(tagged.tags, Optional[List[str]])  # E[mypy-plugin]

    check(Tagged())


def test_read_from_the_class() -> None:
    assert_type(User.name, "Column[String, Never]")  # E[mypy-plugin]
    assert_type(User.id, "Column[Integer, Never]")  # E[mypy-plugin]
    assert_type(User.nickname, "Column[String, None]")  # E[mypy-plugin]
    assert str(User.name == "a") == '"user".user_name = :user_name_1'
    stmt = (
        select(User.id, User.name.label("n"))
        .where(User.name.in_(["a"]), User.score.is_(None))
        .order_by(User.name.desc())
    )
    assert "ORDER BY" in str(stmt)


def test_write() -> None:
    engine = create_engine("sqlite://")
    reg.metadata.create_all(engine, tables=[Table("user", reg.metadata)])
    with Session(engine) as session:
        user = User()
        user.name = "a"
        user.login = "a"
        user.code = "a"
        user.score = 1.0
        user.created = None
        session.add(user)
        session.flush()
        # a SQL expression is a valid value too
        user.score = User.score + 1
        session.commit()
        assert user.score == 2.0
        assert user.code == "A"


def test_column_that_is_not_mapped() -> None:
    column = Column("a", Integer)
    assert_type(column, "Column[Integer, None]")
    assert_type(column.type, Integer)
    table = Table("a", MetaData(), column)
    assert_type(table.c.a, "Column[Any]")
    assert table.c.a is column


def test_arguments() -> None:
    flag = bool(1)
    assert_type(Column(Integer, nullable=flag), "Column[Integer, None]")
    assert_type(
        Column("a", Integer, primary_key=True), "Column[Integer, Never]"
    )
    assert_type(Column(primary_key=True), "Column[NullType, Never]")
    assert_type(Column("a", nullable=False), "Column[NullType, Never]")
    options: Dict[str, Any] = {"nullable": False}
    assert Column(Integer, **options).nullable is False


def test_one_type_parameter() -> None:
    # nothing is known about None, both kinds of columns are accepted
    def name(column: "Column[Integer]") -> str:
        return column.name

    assert name(Column("a", Integer)) == "a"
    assert name(Column("a", Integer, primary_key=True)) == "a"

    # a column without NULL can be used where NULL is possible
    column: "Column[Integer, None]" = Column("a", Integer, nullable=False)
    assert name(column) == "a"


def test_column_in_an_attribute() -> None:
    class Holder:
        def __init__(self, column: "Column[Integer]") -> None:
            self.column = column

    column = Column("a", Integer)
    assert_type(Holder(column).column, "Column[Integer]")
    fk = ForeignKey("b.id")
    Table("c", MetaData(), Column("b_id", fk))
    assert fk.parent is not None
    # mypy also calls __get__() for an annotated attribute or a property
    assert_type(fk.parent, "Column[Any]")  # E[mypy,mypy-plugin]
    assert fk.parent.name == "b_id"


if TYPE_CHECKING:
    number: int = User().name  # E
    User().name.no_such_name  # E
    User().nickname.upper()  # E
    nickname: str = User().nickname  # E
    User().score + 1  # E
    text: str = User.name  # E[mypy,pyright,pyrefly]
    User().no_such_column  # E
    date: datetime = Admin().level  # E
    nullable = Column(Integer)
    not_null: "Column[Integer, Never]" = nullable  # E
