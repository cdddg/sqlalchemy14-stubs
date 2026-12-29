"""inspect() of an object and of a class, also when the base class is Any."""

from typing import Any
from typing import Optional
from typing import Type
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import inspect
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy.engine import Inspector
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import InstanceState
from sqlalchemy.orm import Mapper
from sqlalchemy.orm import registry
from typing_extensions import assert_type

Base: Any = declarative_base()
reg: registry = registry()


class User(Base):  # E[mypy]
    __tablename__ = "user"
    id = Column(Integer, primary_key=True)
    name = Column(String)


class Admin(User):
    def __init__(self, name: Any) -> None:
        super().__init__(name=name)


class Guest(Base):  # E[mypy]
    __tablename__ = "guest"
    id = Column(Integer, primary_key=True)

    def __init__(self, id: Optional[int] = None, **kw: Any) -> None:
        super().__init__(**kw)
        self.id = id

    def __call__(self) -> int:
        return 1


@reg.mapped
class Item:
    __tablename__ = "item"
    id = Column(Integer, primary_key=True)


def test_object() -> None:
    assert_type(inspect(User()), InstanceState)
    assert_type(inspect(Admin("a")), InstanceState)
    assert_type(inspect(Guest(1)), InstanceState)
    assert_type(inspect(Item()), InstanceState)
    assert inspect(User(name="a")).attrs.name.value == "a"
    assert inspect(Admin("a")).transient
    assert inspect(Guest(1)).attrs.id.value == 1
    assert isinstance(inspect(Item()), InstanceState)


def test_class() -> None:
    def table_name(class_: Type[User]) -> Any:
        assert_type(inspect(class_), Mapper)
        return inspect(class_).local_table.name

    assert_type(inspect(User), Mapper)
    assert_type(inspect(Admin), Mapper)
    assert_type(inspect(Guest), Mapper)
    assert_type(inspect(Item), Mapper)
    assert table_name(User) == "user"
    assert inspect(Admin).inherits is inspect(User)
    assert [column.key for column in inspect(Guest).columns] == ["id"]


def test_engine() -> None:
    engine = create_engine("sqlite://")
    assert_type(inspect(engine), Inspector)
    assert inspect(engine).get_table_names() == []
    with engine.connect() as connection:
        assert_type(inspect(connection), Inspector)
        assert isinstance(inspect(connection), Inspector)


if TYPE_CHECKING:
    unknown: Any = None
    assert_type(inspect(unknown), Any)
    inspect(User()).get_table_names()  # E
    inspect(User).get_table_names()  # E
