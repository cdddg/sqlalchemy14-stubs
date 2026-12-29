"""`sqlalchemy/sqlalchemy2-stubs#117`: InstanceState.async_session."""

from typing import Optional
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import inspect
from sqlalchemy import Integer
from sqlalchemy import Table
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import registry
from sqlalchemy.orm import Session
from sqlalchemy.orm.state import InstanceState
from typing_extensions import assert_type

reg: registry = registry()


@reg.mapped
class User:
    __table__ = Table(
        "user", reg.metadata, Column("id", Integer, primary_key=True)
    )
    id: Mapped[int]


def test_async_session() -> None:
    user = User()
    state: InstanceState = inspect(user)
    assert_type(state.async_session, Optional[AsyncSession])
    assert state.async_session is None
    session = AsyncSession()
    session.add(user)
    assert state.async_session is session


def test_sync_session() -> None:
    user = User()
    state: InstanceState = inspect(user)
    session = Session()
    session.add(user)
    assert state.session is session


if TYPE_CHECKING:

    def rejected(state: InstanceState) -> None:
        state.async_session.add(User())  # E
        state.async_session = None  # E
        state.asyncio_session  # E
