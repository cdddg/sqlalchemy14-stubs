from typing import Any
from typing import Generic
from typing import Mapping
from typing import overload
from typing import Sequence
from typing import Tuple
from typing import Type
from typing import TypeVar
from typing import Union

from typing_extensions import Protocol

_T = TypeVar("_T")

class _TypeToInstance(Generic[_T]):
    @overload
    def __get__(self, instance: None, owner: Any) -> Type[_T]: ...
    @overload
    def __get__(self, instance: object, owner: Any) -> _T: ...
    @overload
    def __set__(self, instance: None, value: Type[_T]) -> None: ...
    @overload
    def __set__(self, instance: object, value: _T) -> None: ...

_ExecuteParams = Union[Mapping[Any, Any], Sequence[Mapping[Any, Any]]]
# exec_driver_sql() also has the parameters of the driver, a tuple for each row
_DriverParams = Union[
    _ExecuteParams, Tuple[Any, ...], Sequence[Tuple[Any, ...]]
]
_ExecuteOptions = Mapping[Any, Any]

TypingExecuteOptions = _ExecuteOptions
TypingExecuteParams = _ExecuteParams
TypingDriverParams = _DriverParams
TypingTypeToInstance = _TypeToInstance

_T_co = TypeVar("_T_co", covariant=True)

# Only for the stubs, the base class of Mapped.  select() can not use Mapped: it
# has another base class that is Any, and type checkers handle that differently.
class _MappedValue(Generic[_T_co]): ...

# Only for the stubs, the first overload of __get__() uses it.  No class has this
# attribute, so it is only for a class with a base class that is Any, like the
# result of declarative_base().  Pyrefly also accepts such an instance as None.
class _UnknownBase(Protocol):
    _typing_unknown_base: Any

# Only for the stubs, a SQL type.  _typing_value() is the type of a value, which
# is not always the type argument of TypeEngine.
class _HasPythonValue(Protocol[_T_co]):
    def _typing_value(self) -> _T_co: ...

# The same for an argument that can also be a class, ARRAY(Text).  When pyright
# compares the class Text with _HasPythonValue, it can not read the value of
# Column(Text) any more, so these must be two protocols.
class _HasItemValue(Protocol[_T_co]):
    def _typing_value(self) -> _T_co: ...
