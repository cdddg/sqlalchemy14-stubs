"""A decorator keeps the type of the function, also with ``mypy --strict``."""

from typing import Any
from typing import Dict
from typing import List
from typing import Optional
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import event
from sqlalchemy import Integer
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy.engine import Engine
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.orm import reconstructor
from sqlalchemy.orm import registry
from sqlalchemy.orm import Session
from sqlalchemy.orm import validates
from sqlalchemy.orm.collections import collection
from sqlalchemy.sql.functions import FunctionElement
from typing_extensions import assert_type

reg: registry = registry()


@reg.mapped
class User:
    __tablename__ = "user"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    nick = Column(String)

    @validates("name", "nick")
    def lower(self, key: str, value: str) -> str:
        return value.lower()

    @reconstructor
    def set_loaded(self) -> int:
        self.loaded = True
        return 1


def test_validates() -> None:
    user = User()
    user.name = "ABC"
    assert_type(user.lower("name", "A"), str)
    assert user.lower("name", "A") == "a"
    name: Optional[str] = user.name
    assert name == "abc"


def test_reconstructor() -> None:
    engine = create_engine("sqlite://")
    reg.metadata.create_all(engine)
    with Session(engine) as session:
        session.add(User())
        session.commit()
        session.expunge_all()
        user = session.execute(select(User)).scalar_one()
        assert_type(user, User)
        assert user.loaded
        assert_type(user.set_loaded(), int)


def test_listens_for() -> None:
    engine = create_engine("sqlite://")
    calls: List[str] = []

    @event.listens_for(engine, "connect")
    def on_connect(connection: Any, record: Any) -> None:
        calls.append("connect")

    @event.listens_for(Session, "before_commit", once=True)
    def on_commit(session: Session) -> int:
        calls.append("commit")
        return len(calls)

    with Session(engine) as session:
        session.execute(select(1))
        session.commit()
        session.commit()
        assert calls == ["connect", "commit"]
        result = on_commit(session)
        assert_type(result, int)
        assert result == 3
    assert_type(event.contains(engine, "connect", on_connect), bool)
    assert event.contains(engine, "connect", on_connect) is True

    def not_a_listener(connection: Any, record: Any) -> None:
        ...

    assert event.contains(engine, "connect", not_a_listener) is False


class now(FunctionElement[Any]):
    name = "now"
    inherit_cache = True


@compiles(now)
def compile_now(element: now, compiler: Any, **kw: Any) -> str:
    return "now()"


@compiles(now, "sqlite", "mysql")
def compile_now_sqlite(element: now, compiler: Any, **kw: Any) -> str:
    return "datetime()"


def test_compiles() -> None:
    assert str(select(now())) == "SELECT now() AS now_1"
    engine: Engine = create_engine("sqlite://")
    assert "datetime()" in str(select(now()).compile(engine))
    assert_type(compile_now(now(), None), str)
    assert compile_now(now(), None) == "now()"


class Bag:
    def __init__(self) -> None:
        self.items: Dict[int, Any] = {}

    @collection.appender
    def add(self, item: Any) -> int:
        self.items[id(item)] = item
        return len(self.items)

    @collection.remover
    def remove(self, item: Any) -> None:
        del self.items[id(item)]

    @collection.iterator
    def values(self) -> List[Any]:
        return list(self.items.values())

    @collection.internally_instrumented
    def twice(self, item: Any) -> int:
        return self.add(item) + self.add(item)

    @collection.converter
    def convert(self, items: List[Any]) -> List[Any]:
        return items

    @collection.adds(1)
    def push(self, item: Any) -> int:
        return self.add(item)

    @collection.replaces("item")
    def put(self, item: Any) -> int:
        return self.add(item)

    @collection.removes(1)
    def drop(self, item: Any) -> bool:
        return self.items.pop(id(item), None) is not None

    @collection.removes_return()
    def pop(self) -> int:
        return self.items.popitem()[0]


def test_collection() -> None:
    bag = Bag()
    assert_type(bag.add("a"), int)
    assert_type(bag.values(), List[Any])
    assert_type(bag.twice("a"), int)
    assert_type(bag.convert([1]), List[Any])
    assert_type(bag.push("a"), int)
    assert_type(bag.put("a"), int)
    assert_type(bag.drop("a"), bool)
    bag.add("b")
    assert_type(bag.pop(), int)
    bag.add("c")
    assert_type(bag.remove("c"), None)
    assert bag.values() == []


if TYPE_CHECKING:
    User().lower("name")  # E
    User().lower("name", 1)  # E
    compile_now()  # E
    Bag().add()  # E
    event.listens_for(Engine, "connect")(1)  # E
    compiles(now)(1)  # E

    class Wrong:
        # it has no effect at runtime, the name is include_removes
        @validates("name", include_remove=True)  # E
        def check(self, key: str, value: Any, is_remove: bool) -> Any:
            ...
