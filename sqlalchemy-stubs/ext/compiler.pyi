from typing import Any
from typing import Callable
from typing import TypeVar

from .. import exc as exc
from .. import util as util
from ..sql import sqltypes as sqltypes

_F = TypeVar("_F", bound=Callable[..., Any])

def compiles(class_: Any, *specs: Any) -> Callable[[_F], _F]: ...
def deregister(class_: Any) -> None: ...

class _dispatcher:
    specs: Any = ...
    def __init__(self) -> None: ...
    def __call__(self, element: Any, compiler: Any, **kw: Any): ...
