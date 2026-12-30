from typing import Any
from typing import Callable
from typing import FrozenSet
from typing import Generic
from typing import MutableMapping
from typing import Optional
from typing import overload
from typing import Tuple
from typing import Type
from typing import TypeVar
from typing import Union

from typing_extensions import Protocol

from .._typing import _UnknownBase
from . import attributes as attributes
from . import clsregistry as clsregistry
from . import instrumentation as instrumentation
from . import interfaces as interfaces
from .mapper import Mapper as Mapper
from .. import inspection as inspection
from .. import util as util
from ..sql import FromClause
from ..sql.schema import MetaData as MetaData
from ..util import hybridmethod as hybridmethod
from ..util import hybridproperty as hybridproperty

_T = TypeVar("_T")
_T1 = TypeVar("_T1")
_T_co = TypeVar("_T_co", covariant=True)
_V_co = TypeVar("_V_co", covariant=True)
_DP = TypeVar("_DP", bound=_HasInstanceValue[Any])

# In a declared_attr "cls" is an instance for a type checker, the function is not
# a classmethod there.
def has_inherited_table(cls: Any) -> bool: ...
def synonym_for(name: Any, map_column: bool = ...): ...

class _HasInstanceValue(Protocol[_V_co]):
    def __get__(self, instance: object, owner: Any) -> _V_co: ...

class _HasDeclaredType(Protocol[_T_co]):
    def _typing_declared(self) -> _T_co: ...

# This is also a property when the program runs.  It is not a property here,
# because pyright ignores __get__() of a subclass of property.
class declared_attr(interfaces.TypingMappedAttribute, Generic[_T_co]):
    __doc__: Any = ...
    fget: Callable[[Any], _T_co]
    # The function has no argument in the metadata of a dataclass field.
    #
    # a Column or a property, the value is what these return for an instance
    @overload
    def __new__(
        cls, fget: Callable[..., _DP], cascading: bool = ...
    ) -> _declared_property[_DP]: ...
    @overload
    def __new__(
        cls, fget: Callable[..., None], cascading: bool = ...
    ) -> declared_attr[None]: ...
    @overload
    def __new__(
        cls, fget: Callable[..., Optional[_DP]], cascading: bool = ...
    ) -> _declared_property[_DP]: ...
    # anything else, like __tablename__
    @overload
    def __new__(
        cls, fget: Callable[..., _T1], cascading: bool = ...
    ) -> declared_attr[_T1]: ...
    def _typing_declared(self) -> _T_co: ...
    def __get__(self, instance: Any, owner: Any) -> _T_co: ...
    # Any: Pyrefly does not accept __tablename__ = "a" in a subclass with object
    def __set__(self, instance: Any, value: Any) -> None: ...
    @overload
    @staticmethod
    def cascading(fn: Callable[[Any], _DP]) -> _declared_property[_DP]: ...
    @overload
    @staticmethod
    def cascading(fn: Callable[[Any], None]) -> declared_attr[None]: ...
    @overload
    @staticmethod
    def cascading(
        fn: Callable[[Any], Optional[_DP]],
    ) -> _declared_property[_DP]: ...
    @overload
    @staticmethod
    def cascading(fn: Callable[[Any], _T1]) -> declared_attr[_T1]: ...

# Only for the stubs, see _ColumnSetter in sql/schema.pyi.
class _DeclaredSetter:
    def __set__(self, instance: Any, value: object) -> None: ...

# Only for the stubs.  This can not be an overload of declared_attr.__get__(),
# because mypy does not check the type of self there.
class _declared_property(_DeclaredSetter, declared_attr[_T_co]):
    @overload
    def __get__(
        self: _HasDeclaredType[_HasInstanceValue[_V_co]],
        instance: _UnknownBase,
        owner: Any,
    ) -> _V_co: ...
    @overload
    def __get__(self, instance: None, owner: Any) -> _T_co: ...
    @overload
    def __get__(
        self: _HasDeclaredType[_HasInstanceValue[_V_co]],
        instance: object,
        owner: Any,
    ) -> _V_co: ...

class _stateful_declared_attr(declared_attr):
    kw: Any = ...
    def __init__(self, **kw: Any) -> None: ...
    def __call__(self, fn: Callable[[Any], _T1]) -> declared_attr[_T1]: ...

def declarative_mixin(cls: Type[_T]) -> Type[_T]: ...
def declarative_base(
    bind: Optional[
        Any
    ] = ...,  # NOTE: Deprecated in 1.4, to be removed in 2.0.
    metadata: Optional[MetaData] = ...,
    mapper: Optional[Callable[..., Mapper]] = ...,
    cls: Union[type, Tuple[type, ...]] = ...,
    name: str = ...,
    constructor: Optional[Callable[..., None]] = ...,
    class_registry: Optional[MutableMapping[Any, Any]] = ...,
    metaclass: type = ...,
) -> type: ...

class registry:
    metadata: MetaData
    constructor: Callable[..., None]
    def __init__(
        self,
        metadata: Optional[MetaData] = ...,
        class_registry: Optional[MutableMapping[Any, Any]] = ...,
        constructor: Callable[..., None] = ...,
        _bind: Optional[Any] = ...,
    ) -> None: ...
    @property
    def mappers(self) -> FrozenSet[Mapper]: ...
    def configure(self, cascade: bool = ...) -> None: ...
    def dispose(self, cascade: bool = ...) -> None: ...
    def generate_base(
        self,
        mapper: Optional[Callable[..., Mapper]] = ...,
        cls: Union[type, Tuple[type, ...]] = ...,
        name: str = ...,
        metaclass: type = ...,
    ) -> type: ...
    def mapped(self, cls: Type[_T]) -> Type[_T]: ...
    def as_declarative_base(
        self, **kw: Any
    ) -> Callable[[Type[_T]], Type[_T]]: ...
    def map_declaratively(self, cls: type) -> Mapper: ...
    def map_imperatively(
        self,
        class_: type,
        local_table: Optional[FromClause] = ...,
        **kw: Any,
    ) -> Mapper: ...

_registry = registry

class DeclarativeMeta(type):
    def __init__(
        cls, classname: Any, bases: Any, dict_: Any, **kw: Any
    ) -> None: ...
    def __setattr__(cls, key: Any, value: Any) -> None: ...
    def __delattr__(cls, key: Any) -> None: ...
    metadata: MetaData
    registry: _registry  # Avoid circural reference

def as_declarative(**kw: Any) -> Callable[[Type[_T]], Type[_T]]: ...
