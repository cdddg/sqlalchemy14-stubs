from typing import Any
from typing import Callable
from typing import TypeVar

from .. import exc as exc
from .. import util as util

_F = TypeVar("_F", bound=Callable[..., Any])

CANCEL: Any
NO_RETVAL: Any

def listen(
    target: Any, identifier: Any, fn: Any, *args: Any, **kw: Any
) -> None: ...
def listens_for(
    target: Any, identifier: Any, *args: Any, **kw: Any
) -> Callable[[_F], _F]: ...
def remove(target: Any, identifier: Any, fn: Any) -> None: ...
def contains(target: Any, identifier: Any, fn: Any) -> bool: ...
