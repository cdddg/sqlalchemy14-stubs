"""The bulk methods and other arguments of a Session."""

from typing import Optional
from typing import TYPE_CHECKING

from sqlalchemy import bindparam
from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import Integer
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy import Table
from sqlalchemy import update
from sqlalchemy.engine import CursorResult
from sqlalchemy.engine import Engine
from sqlalchemy.orm import load_only
from sqlalchemy.orm import make_transient
from sqlalchemy.orm import make_transient_to_detached
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import Query
from sqlalchemy.orm import registry
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from typing_extensions import assert_type

reg: registry = registry()


@reg.mapped
class User:
    __table__ = Table(
        "user",
        reg.metadata,
        Column("id", Integer, primary_key=True),
        Column("name", String(10)),
    )
    id: Mapped[int]
    name: Mapped[Optional[str]]


def new_engine() -> Engine:
    engine = create_engine("sqlite://", poolclass=StaticPool)
    reg.metadata.create_all(engine)
    return engine


def test_bulk() -> None:
    with Session(new_engine()) as session:
        users = [User(), User()]
        session.bulk_save_objects(
            users,
            return_defaults=True,
            update_changed_only=False,
            preserve_order=False,
        )
        assert users[0].id == 1
        session.bulk_insert_mappings(
            User, [{"name": "a"}], return_defaults=False, render_nulls=True
        )
        session.bulk_update_mappings(User, [{"id": 1, "name": "b"}])
        names = session.execute(select(User.name).order_by(User.id)).scalars()
        assert names.all() == ["b", None, "a"]


def test_session() -> None:
    engine = new_engine()
    session = Session(
        bind=engine,
        autoflush=False,
        future=True,
        expire_on_commit=False,
        twophase=False,
        info={"a": 1},
        query_cls=Query,
        enable_baked_queries=False,
        binds={User: engine},
    )
    assert session.info == {"a": 1} and not session.autoflush
    session.bind_mapper(User, engine)
    session.bind_table(reg.metadata.tables["user"], engine)
    connection = session.connection(execution_options={"a": 1})
    assert connection.get_execution_options()["a"] == 1
    session.add(User())
    session.flush()
    options = {"synchronize_session": "fetch"}
    result = session.execute(
        update(User).values(name="a"), execution_options=options
    )
    assert_type(result, CursorResult)
    assert (
        session.scalar(
            select(User.name).where(User.id == bindparam("id")), {"id": 1}
        )
        == "a"
    )
    user = session.get(
        User,
        {"id": 1},
        options=[load_only(User.id)],
        populate_existing=True,
        with_for_update={"read": True},
        execution_options={"a": 1},
    )
    assert_type(user, "Optional[User]")
    session.refresh(user, attribute_names=["name"], with_for_update=True)
    session.close()


def test_prepared_objects() -> None:
    with Session(new_engine()) as session:
        user = User()
        session.add(user)
        session.commit()
        make_transient(user)
        assert user not in session
        make_transient_to_detached(user)
        session.add(user)
        assert user in session


if TYPE_CHECKING:
    session = Session()
    session.bulk_insert_mappings(User)  # E
    session.bulk_insert_mappings(User, [1])  # E
    session.bulk_save_objects(1)  # E
    Session(autoflush="no")  # E
    Session(wrong=1)  # E[mypy,mypy-plugin,pyright,pyrefly]
