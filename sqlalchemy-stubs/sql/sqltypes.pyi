from datetime import date
from datetime import datetime
from datetime import time
from datetime import timedelta
from decimal import Decimal
from enum import Enum as _Enum
from typing import Any
from typing import Callable
from typing import ClassVar
from typing import Dict
from typing import Generic
from typing import List
from typing import Mapping
from typing import Optional
from typing import overload
from typing import Tuple
from typing import Type
from typing import Union

from typing_extensions import Literal
from typing_extensions import TypeVar

from .base import SchemaEventTarget
from .elements import BinaryExpression
from .elements import ColumnElement
from .schema import MetaData
from .traversals import HasCacheKey
from .type_api import TypingBindProcessor as _BindProcessor
from .type_api import TypingLiteralProcessor as _LiteralProcessor
from .type_api import TypingResultProcessor as _ResultProcessor
from .type_api import Emulated
from .type_api import TypeDecorator
from .type_api import TypeEngine
from .. import util
from .._typing import _HasItemValue
from ..engine import Connection
from ..engine import Dialect
from ..engine import Engine
from ..engine.mock import MockConnection
from ..util import langhelpers

_T = TypeVar("_T")
_TE = TypeVar("_TE", bound=TypeEngine[Any])
_ST = TypeVar("_ST", bound=SchemaType)
_EN = TypeVar("_EN", bound=Enum[Any])
# the class of the values, or str
_EV = TypeVar("_EV", default=Any)

_NumericType = Union[float, Decimal]
_N = TypeVar("_N", bound=_NumericType)
_NU = TypeVar("_NU", bound=Numeric)
_NV = TypeVar("_NV", bound=_NumericType)
_F = TypeVar("_F", bound=Float)
_JSONType = Union[str, float, bool, Mapping[Any, Any], List[Any], None]

class _LookupExpressionAdapter(Generic[_T]):
    class Comparator(TypeEngine.Comparator[_TE]): ...
    comparator_factory: Type[Comparator[TypeEngine[_T]]] = ...

class Concatenable(Generic[_T]):
    class Comparator(TypeEngine.Comparator[_TE]): ...
    comparator_factory: Type[Comparator[TypeEngine[_T]]] = ...

class Indexable(Generic[_T]):
    class Comparator(TypeEngine.Comparator[_TE]):
        def __getitem__(self, index: Any) -> Any: ...

    comparator_factory: Type[Comparator[TypeEngine[_T]]] = ...

class String(Concatenable[str], TypeEngine[str]):  # type: ignore[misc]
    RETURNS_UNICODE: ClassVar[langhelpers.TypingSymbol] = ...
    RETURNS_BYTES: ClassVar[langhelpers.TypingSymbol] = ...
    RETURNS_CONDITIONAL: ClassVar[langhelpers.TypingSymbol] = ...
    RETURNS_UNKNOWN: ClassVar[langhelpers.TypingSymbol] = ...
    length: Optional[int] = ...
    collation: Optional[str] = ...
    @overload
    def __init__(
        self,
        length: Optional[int] = ...,
        collation: Optional[str] = ...,
        convert_unicode: bool = ...,
        _warn_on_bytestring: bool = ...,
        _expect_unicode: bool = ...,
    ) -> None: ...
    @overload
    def __init__(
        self,
        length: Optional[int],
        collation: Optional[str],
        convert_unicode: Literal["force"],
        unicode_error: str,
        _warn_on_bytestring: bool = ...,
        _expect_unicode: bool = ...,
    ) -> None: ...
    @overload
    def __init__(
        self,
        length: Optional[int],
        *,
        collation: Optional[str] = ...,
        convert_unicode: Literal["force"],
        unicode_error: str,
        _warn_on_bytestring: bool = ...,
        _expect_unicode: bool = ...,
    ) -> None: ...
    @overload
    def __init__(
        self,
        *,
        length: Optional[int] = ...,
        collation: Optional[str] = ...,
        convert_unicode: Literal["force"],
        unicode_error: str,
        _warn_on_bytestring: bool = ...,
        _expect_unicode: bool = ...,
    ) -> None: ...
    def literal_processor(
        self, dialect: Dialect
    ) -> _LiteralProcessor[str]: ...
    def bind_processor(
        self, dialect: Dialect
    ) -> Optional[_BindProcessor[str]]: ...
    def result_processor(
        self, dialect: Dialect, coltype: Any
    ) -> Optional[_ResultProcessor[str]]: ...
    @property
    def python_type(self) -> Union[Type[str], Type[util.text_type]]: ...
    def get_dbapi_type(self, dbapi: Any) -> Any: ...

class Text(String): ...

class Unicode(String):
    def __init__(self, length: Optional[Any] = ..., **kwargs: Any) -> None: ...

class UnicodeText(Text):
    def __init__(self, length: Optional[Any] = ..., **kwargs: Any) -> None: ...

class Integer(_LookupExpressionAdapter[int], TypeEngine[int]):  # type: ignore[misc]
    def get_dbapi_type(self, dbapi: Any) -> Any: ...
    @property
    def python_type(self) -> Type[int]: ...
    def literal_processor(
        self, dialect: Dialect
    ) -> _LiteralProcessor[int]: ...

class SmallInteger(Integer): ...
class BigInteger(Integer): ...

class _NumericCommon(  # type: ignore[misc]
    _LookupExpressionAdapter[_N], TypeEngine[_N], Generic[_N]
):
    precision: Optional[int] = ...
    scale: Optional[int] = ...
    decimal_return_scale: Optional[int] = ...
    asdecimal: bool = ...
    def __init__(
        self,
        precision: Optional[Any] = ...,
        scale: Optional[Any] = ...,
        decimal_return_scale: Optional[Any] = ...,
        asdecimal: bool = ...,
    ) -> None: ...
    def get_dbapi_type(self, dbapi: Any) -> Any: ...
    def literal_processor(self, dialect: Dialect) -> _LiteralProcessor[_N]: ...
    @property
    def python_type(self) -> Union[Type[float], Type[Decimal]]: ...
    def bind_processor(
        self, dialect: Dialect
    ) -> Optional[_BindProcessor[_N]]: ...
    def result_processor(
        self, dialect: Dialect, coltype: Any
    ) -> Optional[_ResultProcessor[_N]]: ...

class Numeric(_NumericCommon[_NumericType]):
    # The value is a float with asdecimal=False.  That is a subclass that is only
    # in the stubs, and not a type argument of Numeric: new versions of mypy use
    # Any when a generic class is passed, like Column(Numeric).
    def _typing_value(self) -> Decimal: ...
    @overload
    def __new__(
        cls: Type[_NU],
        precision: Optional[Any] = ...,
        scale: Optional[Any] = ...,
        decimal_return_scale: Optional[Any] = ...,
        asdecimal: Literal[True] = ...,
    ) -> _NU: ...
    @overload
    def __new__(
        cls,
        precision: Optional[Any] = ...,
        scale: Optional[Any] = ...,
        decimal_return_scale: Optional[Any] = ...,
        *,
        asdecimal: Literal[False],
    ) -> _NumericValue[float]: ...
    @overload
    def __new__(
        cls,
        precision: Optional[Any],
        scale: Optional[Any],
        decimal_return_scale: Optional[Any],
        asdecimal: Literal[False],
    ) -> _NumericValue[float]: ...
    @overload
    def __new__(
        cls,
        precision: Optional[Any] = ...,
        scale: Optional[Any] = ...,
        decimal_return_scale: Optional[Any] = ...,
        asdecimal: bool = ...,
    ) -> _NumericValue[Union[float, Decimal]]: ...
    # a subclass can have other arguments, __new__() gets them as well
    @overload
    def __new__(cls: Type[_NU], *args: Any, **kw: Any) -> _NU: ...

class _NumericValue(Numeric, Generic[_NV]):
    def _typing_value(self) -> _NV: ...  # type: ignore[override]

# Only for the stubs.  It is the first base class of Float, because the mypy
# plugin takes the type of a value from there.  __init__() is not in Float, because
# mypy does not use __new__() when both are in the same class.
class _FloatCommon(_LookupExpressionAdapter[float], TypeEngine[float]):  # type: ignore[misc]
    def __init__(
        self,
        precision: Optional[Any] = ...,
        asdecimal: bool = ...,
        decimal_return_scale: Optional[Any] = ...,
    ) -> None: ...

class Float(_FloatCommon, Numeric):  # type: ignore[misc]
    scale: Optional[int] = ...
    precision: Optional[int] = ...
    asdecimal: bool = ...
    decimal_return_scale: Optional[int] = ...
    def _typing_value(self) -> float: ...  # type: ignore[override]
    @overload
    def __new__(
        cls: Type[_F],
        precision: Optional[Any] = ...,
        asdecimal: Literal[False] = ...,
        decimal_return_scale: Optional[Any] = ...,
    ) -> _F: ...
    @overload
    def __new__(
        cls,
        precision: Optional[Any] = ...,
        *,
        asdecimal: Literal[True],
        decimal_return_scale: Optional[Any] = ...,
    ) -> _FloatValue[Decimal]: ...
    @overload
    def __new__(
        cls,
        precision: Optional[Any] = ...,
        asdecimal: bool = ...,
        decimal_return_scale: Optional[Any] = ...,
    ) -> _FloatValue[Any]: ...
    # see Numeric
    @overload
    def __new__(cls: Type[_F], *args: Any, **kw: Any) -> _F: ...

class _FloatValue(Float, Generic[_NV]):
    def _typing_value(self) -> _NV: ...  # type: ignore[override]

class DateTime(_LookupExpressionAdapter[datetime], TypeEngine[datetime]):  # type: ignore[misc]
    timezone: bool = ...
    def __init__(self, timezone: bool = ...) -> None: ...
    def get_dbapi_type(self, dbapi: Any) -> Any: ...
    @property
    def python_type(self) -> Type[datetime]: ...

class Date(_LookupExpressionAdapter[date], TypeEngine[date]):  # type: ignore[misc]
    def get_dbapi_type(self, dbapi: Any) -> Any: ...
    @property
    def python_type(self) -> Type[date]: ...

class Time(_LookupExpressionAdapter[time], TypeEngine[time]):  # type: ignore[misc]
    timezone: bool = ...
    def __init__(self, timezone: bool = ...) -> None: ...
    def get_dbapi_type(self, dbapi: Any) -> Any: ...
    @property
    def python_type(self) -> Type[time]: ...

class _Binary(TypeEngine[util.binary_type]):
    length: Optional[int] = ...
    def __init__(self, length: Optional[Any] = ...) -> None: ...
    def literal_processor(
        self, dialect: Dialect
    ) -> _LiteralProcessor[util.binary_type]: ...
    @property
    def python_type(self) -> Type[util.binary_type]: ...
    def bind_processor(
        self, dialect: Dialect
    ) -> Optional[_BindProcessor[util.binary_type]]: ...
    def result_processor(
        self, dialect: Dialect, coltype: Any
    ) -> _ResultProcessor[util.binary_type]: ...
    def coerce_compared_value(
        self, op: Any, value: Any
    ) -> TypeEngine[Any]: ...
    def get_dbapi_type(self, dbapi: Any) -> Any: ...

class LargeBinary(_Binary):
    def __init__(self, length: Optional[Any] = ...) -> None: ...

class SchemaType(SchemaEventTarget):
    name: Optional[str] = ...
    schema: Optional[str] = ...
    metadata: Optional[MetaData] = ...
    inherit_schema: bool = ...
    def __init__(
        self,
        name: Optional[Any] = ...,
        schema: Optional[Any] = ...,
        metadata: Optional[Any] = ...,
        inherit_schema: bool = ...,
        quote: Optional[Any] = ...,
        _create_events: bool = ...,
    ) -> None: ...
    def copy(self: _ST, **kw: Any) -> _ST: ...
    def adapt(self, __impltype: Type[_T], **kw: Any) -> _T: ...
    @property
    def bind(self) -> Optional[Union[Engine, Connection]]: ...
    def create(
        self,
        bind: Optional[Union[Engine, Connection, MockConnection]] = ...,
        checkfirst: bool = ...,
    ) -> None: ...
    def drop(
        self,
        bind: Optional[Union[Engine, Connection, MockConnection]] = ...,
        checkfirst: bool = ...,
    ) -> None: ...

class Enum(Emulated, String, SchemaType, Generic[_EV]):
    enums: List[str] = ...
    enum_class: Optional[Type[_EV]] = ...
    native_enum: bool = ...
    create_constraint: bool = ...
    validate_strings: bool = ...
    values_callable: Optional[Callable[[Any], Any]] = ...
    def _typing_value(self) -> _EV: ...  # type: ignore[override]
    @overload
    def __init__(self: Enum[str], *enums: str, **kw: Any) -> None: ...
    @overload
    def __init__(self, __enum: Type[_EV], **kw: Any) -> None: ...
    @property
    def sort_key_function(self) -> util._SortKeyFunction: ...  # type: ignore[override]
    @property
    def native(self) -> bool: ...

    class Comparator(String.Comparator["Enum"]): ...
    comparator_factory: Type[Comparator] = ...  # type: ignore[assignment]
    def as_generic(self: _EN, allow_nulltype: bool = ...) -> _EN: ...
    def adapt_to_emulated(self, impltype: Type[_T], **kw: Any) -> _T: ...
    def adapt(self, __impltype: Type[_T], **kw: Any) -> _T: ...
    def literal_processor(
        self, dialect: Dialect
    ) -> _LiteralProcessor[str]: ...
    def bind_processor(self, dialect: Dialect) -> _BindProcessor[str]: ...
    def result_processor(
        self, dialect: Dialect, coltype: Any
    ) -> _ResultProcessor[str]: ...
    def copy(self: _EN, **kw: Any) -> _EN: ...
    @property
    def python_type(self) -> Union[Type[_Enum], Type[str], Type[util.text_type]]: ...  # type: ignore[override]

class PickleType(TypeDecorator[Any]):
    impl: Any = ...
    protocol: int = ...
    pickler: Any = ...
    comparator: Optional[Callable[[Any, Any], Any]] = ...
    def __init__(
        self,
        protocol: Any = ...,
        pickler: Optional[Any] = ...,
        comparator: Optional[Any] = ...,
        impl: Optional[Union[TypeEngine[Any], Type[TypeEngine[Any]]]] = ...,
    ) -> None: ...
    def __reduce__(self) -> Any: ...
    def bind_processor(self, dialect: Dialect) -> _BindProcessor[Any]: ...
    def result_processor(
        self, dialect: Dialect, coltype: Any
    ) -> _ResultProcessor[Any]: ...
    def compare_values(self, x: Any, y: Any) -> bool: ...

class Boolean(Emulated, TypeEngine[bool], SchemaType):  # type: ignore[misc]
    native: bool = ...
    create_constraint: bool = ...
    name: Optional[str] = ...
    def __init__(
        self,
        create_constraint: bool = ...,
        name: Optional[Any] = ...,
        _create_events: bool = ...,
    ) -> None: ...
    @property
    def python_type(self) -> Type[bool]: ...
    def literal_processor(
        self, dialect: Dialect
    ) -> _LiteralProcessor[bool]: ...
    def bind_processor(self, dialect: Dialect) -> _BindProcessor[bool]: ...
    def result_processor(
        self, dialect: Dialect, coltype: Any
    ) -> _ResultProcessor[bool]: ...

class _AbstractInterval(_LookupExpressionAdapter[_T], TypeEngine[_T]):  # type: ignore[misc]
    def coerce_compared_value(
        self, op: Any, value: Any
    ) -> TypeEngine[Any]: ...

# "comparator_factory" of "_LookupExpressionAdapter" and "TypeDecorator" are incompatible
class Interval(Emulated, _AbstractInterval[timedelta], TypeDecorator[timedelta]):  # type: ignore[misc]
    impl: Any = ...
    epoch: datetime = ...
    native: bool = ...
    second_precision: Optional[float] = ...
    day_precision: Optional[float] = ...
    def __init__(
        self,
        native: bool = ...,
        second_precision: Optional[float] = ...,
        day_precision: Optional[float] = ...,
    ) -> None: ...
    @property
    def python_type(self) -> Type[timedelta]: ...
    def adapt_to_emulated(self, impltype: Type[_T], **kw: Any) -> _T: ...
    def bind_processor(
        self, dialect: Dialect
    ) -> _BindProcessor[timedelta]: ...
    def result_processor(
        self, dialect: Dialect, coltype: Any
    ) -> _ResultProcessor[timedelta]: ...

class JSON(
    Indexable[_JSONType],
    TypeEngine[_JSONType],
):
    def _typing_value(self) -> Any: ...
    hashable: bool = ...
    NULL: Any = ...
    none_as_null: bool = ...
    should_evaluate_none: bool = ...
    def __init__(self, none_as_null: bool = ...) -> None: ...

    class JSONElementType(TypeEngine[Union[int, util.text_type]]):
        def string_bind_processor(
            self, dialect: Dialect
        ) -> Optional[_BindProcessor[util.text_type]]: ...
        def string_literal_processor(
            self, dialect: Dialect
        ) -> Optional[_LiteralProcessor[util.text_type]]: ...
        def bind_processor(
            self, dialect: Dialect
        ) -> _BindProcessor[Union[int, util.text_type]]: ...
        def literal_processor(
            self, dialect: Dialect
        ) -> _LiteralProcessor[Union[int, util.text_type]]: ...

    class JSONIndexType(JSONElementType): ...
    class JSONIntIndexType(JSONIndexType): ...
    class JSONStrIndexType(JSONIndexType): ...
    class JSONPathType(JSONElementType): ...

    class Comparator(
        Indexable.Comparator["JSON"], Concatenable.Comparator["JSON"]
    ):
        def as_boolean(self) -> ColumnElement[Boolean]: ...
        def as_string(self) -> ColumnElement[String]: ...
        def as_integer(self) -> ColumnElement[Integer]: ...
        def as_float(self) -> ColumnElement[Float]: ...
        def as_numeric(
            self, precision: Any, scale: Any, asdecimal: bool = ...
        ) -> ColumnElement[Numeric]: ...
        def as_json(self) -> ColumnElement[JSON]: ...

    comparator_factory: Type[Comparator] = ...  # type: ignore[assignment]
    @property
    def python_type(self) -> Type[Dict[Any, Any]]: ...
    def bind_processor(
        self, dialect: Dialect
    ) -> _BindProcessor[_JSONType]: ...
    def result_processor(
        self, dialect: Dialect, coltype: Any
    ) -> _ResultProcessor[_JSONType]: ...

class ARRAY(
    SchemaEventTarget,
    Indexable[List[_T]],
    Concatenable[List[_T]],
    TypeEngine[List[_T]],
):
    class Comparator(
        Indexable.Comparator["ARRAY[_T]"],
        Concatenable.Comparator["ARRAY[_T]"],
    ):
        def contains(self, *arg: Any, **kw: Any) -> None: ...  # type: ignore[override]
        def any(
            self, other: Any, operator: Optional[Any] = ...
        ) -> BinaryExpression[Any]: ...
        def all(
            self, other: Any, operator: Optional[Any] = ...
        ) -> BinaryExpression[Any]: ...

    comparator_factory: Type[Comparator[_T]] = ...  # type: ignore[assignment]
    item_type: TypeEngine[_T] = ...
    as_tuple: bool = ...
    dimensions: Optional[int] = ...
    zero_indexes: bool = ...
    # The value is a list of the items, or something else (a tuple, or a list of
    # lists).  The overloads for a class are first, because pyright does not find
    # the type of an item after it compared a class with the protocol.
    @overload
    def __init__(
        self,
        item_type: Type[_HasItemValue[_T]],
        as_tuple: Literal[False] = ...,
        dimensions: Optional[Literal[1]] = ...,
        zero_indexes: bool = ...,
    ) -> None: ...
    @overload
    def __init__(
        self: ARRAY[Any],
        item_type: Type[TypeEngine[Any]],
        as_tuple: bool,
        dimensions: Optional[int] = ...,
        zero_indexes: bool = ...,
    ) -> None: ...
    @overload
    def __init__(
        self: ARRAY[Any],
        item_type: Type[TypeEngine[Any]],
        as_tuple: bool = ...,
        *,
        dimensions: Optional[int],
        zero_indexes: bool = ...,
    ) -> None: ...
    @overload
    def __init__(
        self,
        item_type: _HasItemValue[_T],
        as_tuple: Literal[False] = ...,
        dimensions: Optional[Literal[1]] = ...,
        zero_indexes: bool = ...,
    ) -> None: ...
    @overload
    def __init__(
        self: ARRAY[Any],
        item_type: TypeEngine[Any],
        as_tuple: bool,
        dimensions: Optional[int] = ...,
        zero_indexes: bool = ...,
    ) -> None: ...
    @overload
    def __init__(
        self: ARRAY[Any],
        item_type: TypeEngine[Any],
        as_tuple: bool = ...,
        *,
        dimensions: Optional[int],
        zero_indexes: bool = ...,
    ) -> None: ...
    @property
    def hashable(self) -> bool: ...  # type: ignore[override]
    @property
    def python_type(self) -> Type[List[Any]]: ...
    def compare_values(self, x: Any, y: Any) -> bool: ...

class TupleType(TypeEngine[_TE]):
    types: Tuple[_TE, ...] = ...
    def __init__(self, *types: _TE) -> None: ...

class REAL(Float): ...
class FLOAT(Float): ...

class NUMERIC(Numeric):
    @overload
    def __new__(
        cls: Type[_NU],
        precision: Optional[Any] = ...,
        scale: Optional[Any] = ...,
        decimal_return_scale: Optional[Any] = ...,
        asdecimal: Literal[True] = ...,
    ) -> _NU: ...
    @overload
    def __new__(
        cls,
        precision: Optional[Any] = ...,
        scale: Optional[Any] = ...,
        decimal_return_scale: Optional[Any] = ...,
        *,
        asdecimal: Literal[False],
    ) -> _NUMERICValue[float]: ...
    @overload
    def __new__(
        cls,
        precision: Optional[Any],
        scale: Optional[Any],
        decimal_return_scale: Optional[Any],
        asdecimal: Literal[False],
    ) -> _NUMERICValue[float]: ...
    @overload
    def __new__(
        cls,
        precision: Optional[Any] = ...,
        scale: Optional[Any] = ...,
        decimal_return_scale: Optional[Any] = ...,
        asdecimal: bool = ...,
    ) -> _NUMERICValue[Union[float, Decimal]]: ...
    # see Numeric
    @overload
    def __new__(cls: Type[_NU], *args: Any, **kw: Any) -> _NU: ...

class _NUMERICValue(NUMERIC, Generic[_NV]):
    def _typing_value(self) -> _NV: ...  # type: ignore[override]

class DECIMAL(Numeric):
    @overload
    def __new__(
        cls: Type[_NU],
        precision: Optional[Any] = ...,
        scale: Optional[Any] = ...,
        decimal_return_scale: Optional[Any] = ...,
        asdecimal: Literal[True] = ...,
    ) -> _NU: ...
    @overload
    def __new__(
        cls,
        precision: Optional[Any] = ...,
        scale: Optional[Any] = ...,
        decimal_return_scale: Optional[Any] = ...,
        *,
        asdecimal: Literal[False],
    ) -> _DECIMALValue[float]: ...
    @overload
    def __new__(
        cls,
        precision: Optional[Any],
        scale: Optional[Any],
        decimal_return_scale: Optional[Any],
        asdecimal: Literal[False],
    ) -> _DECIMALValue[float]: ...
    @overload
    def __new__(
        cls,
        precision: Optional[Any] = ...,
        scale: Optional[Any] = ...,
        decimal_return_scale: Optional[Any] = ...,
        asdecimal: bool = ...,
    ) -> _DECIMALValue[Union[float, Decimal]]: ...
    # see Numeric
    @overload
    def __new__(cls: Type[_NU], *args: Any, **kw: Any) -> _NU: ...

class _DECIMALValue(DECIMAL, Generic[_NV]):
    def _typing_value(self) -> _NV: ...  # type: ignore[override]

class INTEGER(Integer): ...

INT = INTEGER

class SMALLINT(SmallInteger): ...
class BIGINT(BigInteger): ...

class TIMESTAMP(DateTime):
    def __init__(self, timezone: bool = ...) -> None: ...
    def get_dbapi_type(self, dbapi: Any) -> Any: ...

class DATETIME(DateTime): ...
class DATE(Date): ...
class TIME(Time): ...
class TEXT(Text): ...
class CLOB(Text): ...
class VARCHAR(String): ...
class NVARCHAR(Unicode): ...
class CHAR(String): ...
class NCHAR(Unicode): ...
class BLOB(LargeBinary): ...
class BINARY(_Binary): ...
class VARBINARY(_Binary): ...
class BOOLEAN(Boolean): ...

class NullType(TypeEngine[None]):
    def _typing_value(self) -> Any: ...
    hashable: bool = ...
    def literal_processor(
        self, dialect: Dialect
    ) -> _LiteralProcessor[None]: ...

    class Comparator(TypeEngine.Comparator["NullType"]): ...
    comparator_factory: Type[Comparator] = ...  # type: ignore[assignment]

class TableValueType(HasCacheKey, TypeEngine[Any]):
    def __init__(self, *elements: Any) -> None: ...

class MatchType(Boolean): ...

NULLTYPE: NullType
BOOLEANTYPE: Boolean
STRINGTYPE: String
INTEGERTYPE: Integer
MATCHTYPE: MatchType
TABLEVALUE: TableValueType

TypingBinary = _Binary
TypingAbstractInterval = _AbstractInterval
