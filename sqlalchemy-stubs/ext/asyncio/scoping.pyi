from typing import Any
from typing import Callable
from typing import Generic

from typing_extensions import TypeVar

from .session import (
    TypingAsyncSessionTypingCommon as _AsyncSessionTypingCommon,
)
from .session import AsyncSession
from ...orm.scoping import ScopedSessionMixin
from ...util import ScopedRegistry

_AS = TypeVar("_AS", bound=AsyncSession, default=AsyncSession)

class async_scoped_session(
    _AsyncSessionTypingCommon, ScopedSessionMixin[_AS], Generic[_AS]
):
    session_factory: Callable[..., _AS] = ...
    registry: ScopedRegistry = ...
    def __init__(
        self,
        session_factory: Callable[..., _AS],
        scopefunc: Callable[..., Any],
    ) -> None: ...
    async def remove(self) -> None: ...
