"""The base class of a model is Any, like the result of declarative_base().

mypy without the plugin does not accept ``Base = declarative_base()`` as a base
class, so ``Base`` has an annotation here.
"""

from typing import Any
from typing import List
from typing import Optional
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import Integer
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy.ext.hybrid import hybrid_method
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import declared_attr
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import RelationshipProperty
from sqlalchemy.orm import Session
from typing_extensions import assert_type

Base: Any = declarative_base()


class User(Base):  # E[mypy]
    __tablename__ = "user"
    id = Column(Integer, primary_key=True)
    name = Column(String)


def test_instance() -> None:
    def check(user: User) -> None:
        number: Optional[int] = user.id
        assert number == 1
        name: Optional[str] = user.name
        assert name == "a"

    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add(User(id=1, name="a"))
        session.flush()
        session.expire_all()
        check(session.execute(select(User)).scalar_one())


def test_class() -> None:
    assert str(User.id == 1) == '"user".id = :id_1'
    assert str(User.name.is_(None)) == '"user".name IS NULL'


if TYPE_CHECKING:
    Unknown: Any = object

    class Values(Unknown):  # E[mypy,mypy-plugin]
        column = Column(Integer, nullable=False)
        nullable = Column(String)
        mapped: Mapped[int]
        items: RelationshipProperty[List[int]]

        @declared_attr
        def declared(cls) -> "RelationshipProperty[List[str]]":
            raise NotImplementedError()

        @hybrid_property
        def hybrid(self) -> int:
            return 1

        @hybrid_method
        def method(self, prefix: str) -> str:
            return prefix

    def values(value: Values) -> None:
        assert_type(value.column, int)
        assert_type(value.nullable, Optional[str])
        assert_type(value.mapped, int)
        assert_type(value.items, List[int])
        assert_type(value.declared, List[str])
        assert_type(value.hybrid, int)
        assert_type(value.method("a"), str)
        wrong: str = value.column  # E

    assert_type(Values.mapped, Mapped[int])
    assert_type(Values.items, RelationshipProperty[List[int]])
    assert_type(Values.hybrid, Mapped[int])
