"""inspect() of an object."""

from typing import Any
from typing import Dict
from typing import Optional
from typing import Set
from typing import Tuple
from typing import Type
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import inspect
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy.orm import AttributeState
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import InstanceState
from sqlalchemy.orm import Mapper
from sqlalchemy.orm import Session
from sqlalchemy.orm.attributes import AttributeImpl
from sqlalchemy.orm.attributes import History
from sqlalchemy.orm.attributes import PASSIVE_OFF
from sqlalchemy.orm.base import attribute_str
from sqlalchemy.orm.base import instance_str
from sqlalchemy.orm.base import object_state
from sqlalchemy.orm.base import state_attribute_str
from sqlalchemy.orm.base import state_class_str
from sqlalchemy.orm.base import state_str
from sqlalchemy.util import ImmutableProperties
from typing_extensions import assert_type

Base: Any = declarative_base()


class User(Base):  # E[mypy]
    __tablename__ = "user"
    id = Column(Integer, primary_key=True)
    name = Column(String)


def session_of(user: User) -> Optional[Session]:
    return inspect(user).session


def test_states() -> None:
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    user = User(id=1, name="a")
    state = inspect(user)
    assert_type(state, InstanceState)
    assert isinstance(state, InstanceState)
    assert_type(state.transient, bool)
    assert_type(state.pending, bool)
    assert_type(state.persistent, bool)
    assert_type(state.deleted, bool)
    assert_type(state.was_deleted, bool)
    assert_type(state.detached, bool)
    assert_type(state.has_identity, bool)
    assert_type(state.identity, "Optional[Tuple[Any, ...]]")
    assert_type(
        state.identity_key,
        "Optional[Tuple[Type[Any], Tuple[Any, ...], Optional[Any]]]",
    )
    assert_type(
        state.key, "Optional[Tuple[Type[Any], Tuple[Any, ...], Optional[Any]]]"
    )
    assert state.transient
    assert state.identity is None
    with Session(engine) as session:
        session.add(user)
        assert inspect(user).pending
        session.commit()
        assert inspect(user).persistent
        assert inspect(user).has_identity
        identity = inspect(user).identity
        assert identity is not None and identity[0] == 1
        identity_key = inspect(user).identity_key
        assert identity_key is not None
        class_, primary_key, token = identity_key
        assert class_ is User
        assert primary_key == (1,)
        assert token is None
        assert session_of(user) is session
        session.delete(user)
        session.flush()
        assert inspect(user).deleted
        session.commit()
        assert inspect(user).was_deleted
    assert inspect(user).detached
    assert session_of(user) is None


def test_attributes() -> None:
    user = User(id=1, name="a")
    state = inspect(user)
    assert_type(state.mapper, Mapper)
    assert_type(state.class_, "Type[Any]")
    assert_type(state.dict, "Dict[str, Any]")
    assert_type(state.unmodified, "Set[str]")
    assert_type(state.unloaded, "Set[str]")
    assert_type(state.unloaded_expirable, "Set[str]")
    assert_type(state.expired_attributes, "Set[str]")
    assert_type(state.committed_state, "Dict[str, Any]")
    assert_type(state.info, "Dict[Any, Any]")
    assert_type(state.attrs, "ImmutableProperties[str, AttributeState]")
    assert_type(state.attrs.name, AttributeState)
    assert_type(state.attrs["name"].history, History)
    assert_type(state.attrs.name.key, str)
    assert_type(state.attrs.name.state, InstanceState)
    assert_type(state.get_history("name", PASSIVE_OFF), History)
    assert_type(state.unmodified_intersection(["id", "name"]), "Set[str]")
    assert_type(state.parents, "Dict[Any, Any]")
    assert_type(state.get_impl("name"), AttributeImpl)
    assert_type(object_state(user), InstanceState)
    assert_type(instance_str(user), str)
    assert_type(state_str(state), str)
    assert_type(state_class_str(state), str)
    assert_type(attribute_str(user, "name"), str)
    assert_type(state_attribute_str(state, "name"), str)
    assert attribute_str(user, "name").endswith(".name")
    assert state.get_impl("name").key == "name"
    assert state.mapper.class_ is User
    assert state.class_ is User
    assert state.dict["name"] == "a"
    assert state.object is user
    assert state.obj() is user
    assert state.unmodified == set()
    assert state.attrs.name.value == "a"
    assert state.attrs["name"].loaded_value == "a"
    assert state.attrs.name.history.added == ["a"]
    assert state.attrs.keys() == ["id", "name"]
    assert {attr.key: attr.value for attr in state.attrs} == {
        "id": 1,
        "name": "a",
    }
    assert state.get_history("name", PASSIVE_OFF).has_changes()
    assert object_state(user) is state


if TYPE_CHECKING:
    inspect(User()).sesion  # E
    # can be None
    inspect(User()).session.commit()  # E
    inspect(User()).identity[0]  # E
    inspect(User()).attrs.name.histry  # E
    inspect(User()).unloaded.foo  # E
    persistent: str = inspect(User()).persistent  # E
