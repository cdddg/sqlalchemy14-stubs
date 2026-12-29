from typing import Any
from typing import overload
from typing import Type

from typing_extensions import Protocol

from . import exc as exc
from . import util as util
from ._typing import _UnknownBase
from .engine.base import Connection
from .engine.base import Engine
from .engine.reflection import Inspector
from .orm import InstanceState
from .orm import Mapper

# Only for the stubs, an instance of a class with a base class that is Any, like
# the result of declarative_base().  Without this it would be an Engine, because
# it is compatible with everything.
#
# The class itself must not match: Pyrefly compares __mro__ with the one of the
# class, and pyright compares __call__() with the constructor.
class _UnknownBaseInstance(_UnknownBase, Protocol):
    __mro__: None
    def __call__(self, __never: None) -> None: ...

@overload
def inspect(
    subject: _UnknownBaseInstance, raiseerr: bool = ...
) -> InstanceState: ...
@overload
def inspect(subject: Engine, raiseerr: bool = ...) -> Inspector: ...
@overload
def inspect(subject: Connection, raiseerr: bool = ...) -> Inspector: ...
@overload
def inspect(subject: Type, raiseerr: bool = ...) -> Mapper: ...
@overload
def inspect(subject: object, raiseerr: bool = ...) -> InstanceState: ...
@overload
def inspect(subject: Any, raiseerr: bool = ...) -> Any: ...
