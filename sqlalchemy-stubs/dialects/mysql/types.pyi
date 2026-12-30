from decimal import Decimal
from typing import Any
from typing import Generic
from typing import Optional
from typing import overload
from typing import Type
from typing import TypeVar
from typing import Union

from typing_extensions import Literal

from ... import exc as exc
from ...sql import sqltypes as sqltypes
from ...sql import type_api as type_api
from ... import util as util

_NU = TypeVar("_NU", bound=sqltypes.Numeric)
_NV = TypeVar("_NV", bound=Union[float, Decimal])

class _NumericType:
    unsigned: Any = ...
    zerofill: Any = ...
    def __init__(
        self, unsigned: bool = ..., zerofill: bool = ..., **kw: Any
    ) -> None: ...

class _FloatType(_NumericType, sqltypes.Float):
    scale: Any = ...
    def __init__(
        self,
        precision: Optional[Any] = ...,
        scale: Optional[Any] = ...,
        asdecimal: bool = ...,
        **kw: Any,
    ) -> None: ...

class _IntegerType(_NumericType, sqltypes.Integer):
    display_width: Any = ...
    def __init__(
        self, display_width: Optional[Any] = ..., **kw: Any
    ) -> None: ...

class _StringType(sqltypes.String):
    charset: Any = ...
    ascii: Any = ...
    unicode: Any = ...
    binary: Any = ...
    national: Any = ...
    def __init__(
        self,
        charset: Optional[Any] = ...,
        collation: Optional[Any] = ...,
        ascii: bool = ...,
        binary: bool = ...,
        unicode: bool = ...,
        national: bool = ...,
        **kw: Any,
    ) -> None: ...

class _MatchType(sqltypes.Float, sqltypes.MatchType):
    def __init__(self, **kw: Any) -> None: ...

# Only for the stubs.  When __init__ and __new__ are in the same class, mypy uses
# __init__ and does not see asdecimal=False.
class _DecimalType(_NumericType):
    def __init__(
        self,
        precision: Optional[Any] = ...,
        scale: Optional[Any] = ...,
        asdecimal: bool = ...,
        **kw: Any,
    ) -> None: ...

class NUMERIC(_DecimalType, sqltypes.NUMERIC):
    @overload
    def __new__(
        cls: Type[_NU],
        precision: Optional[Any] = ...,
        scale: Optional[Any] = ...,
        asdecimal: Literal[True] = ...,
        **kw: Any,
    ) -> _NU: ...
    @overload
    def __new__(
        cls,
        precision: Optional[Any] = ...,
        scale: Optional[Any] = ...,
        *,
        asdecimal: Literal[False],
        **kw: Any,
    ) -> _NUMERICValue[float]: ...
    @overload
    def __new__(
        cls,
        precision: Optional[Any],
        scale: Optional[Any],
        asdecimal: Literal[False],
        **kw: Any,
    ) -> _NUMERICValue[float]: ...
    @overload
    def __new__(
        cls,
        precision: Optional[Any] = ...,
        scale: Optional[Any] = ...,
        asdecimal: bool = ...,
        **kw: Any,
    ) -> _NUMERICValue[Union[float, Decimal]]: ...

class _NUMERICValue(NUMERIC, Generic[_NV]):
    def _typing_value(self) -> _NV: ...  # type: ignore[override]

class DECIMAL(_DecimalType, sqltypes.DECIMAL):
    @overload
    def __new__(
        cls: Type[_NU],
        precision: Optional[Any] = ...,
        scale: Optional[Any] = ...,
        asdecimal: Literal[True] = ...,
        **kw: Any,
    ) -> _NU: ...
    @overload
    def __new__(
        cls,
        precision: Optional[Any] = ...,
        scale: Optional[Any] = ...,
        *,
        asdecimal: Literal[False],
        **kw: Any,
    ) -> _DECIMALValue[float]: ...
    @overload
    def __new__(
        cls,
        precision: Optional[Any],
        scale: Optional[Any],
        asdecimal: Literal[False],
        **kw: Any,
    ) -> _DECIMALValue[float]: ...
    @overload
    def __new__(
        cls,
        precision: Optional[Any] = ...,
        scale: Optional[Any] = ...,
        asdecimal: bool = ...,
        **kw: Any,
    ) -> _DECIMALValue[Union[float, Decimal]]: ...

class _DECIMALValue(DECIMAL, Generic[_NV]):
    def _typing_value(self) -> _NV: ...  # type: ignore[override]

# DOUBLE and REAL return Decimal objects, but FLOAT does not
class DOUBLE(_FloatType):
    def _typing_value(self) -> Decimal: ...  # type: ignore[override]
    @overload
    def __new__(
        cls: Type[_NU],
        precision: Optional[Any] = ...,
        scale: Optional[Any] = ...,
        asdecimal: Literal[True] = ...,
        **kw: Any,
    ) -> _NU: ...
    @overload
    def __new__(
        cls,
        precision: Optional[Any] = ...,
        scale: Optional[Any] = ...,
        *,
        asdecimal: Literal[False],
        **kw: Any,
    ) -> _DOUBLEValue[float]: ...
    @overload
    def __new__(
        cls,
        precision: Optional[Any] = ...,
        scale: Optional[Any] = ...,
        asdecimal: bool = ...,
        **kw: Any,
    ) -> _DOUBLEValue[Any]: ...

class _DOUBLEValue(DOUBLE, Generic[_NV]):
    def _typing_value(self) -> _NV: ...  # type: ignore[override]

class REAL(_FloatType, sqltypes.REAL):
    def _typing_value(self) -> Decimal: ...  # type: ignore[override]
    @overload
    def __new__(
        cls: Type[_NU],
        precision: Optional[Any] = ...,
        scale: Optional[Any] = ...,
        asdecimal: Literal[True] = ...,
        **kw: Any,
    ) -> _NU: ...
    @overload
    def __new__(
        cls,
        precision: Optional[Any] = ...,
        scale: Optional[Any] = ...,
        *,
        asdecimal: Literal[False],
        **kw: Any,
    ) -> _REALValue[float]: ...
    @overload
    def __new__(
        cls,
        precision: Optional[Any] = ...,
        scale: Optional[Any] = ...,
        asdecimal: bool = ...,
        **kw: Any,
    ) -> _REALValue[Any]: ...

class _REALValue(REAL, Generic[_NV]):
    def _typing_value(self) -> _NV: ...  # type: ignore[override]

class FLOAT(_FloatType, sqltypes.FLOAT):
    @overload
    def __new__(
        cls: Type[_NU],
        precision: Optional[Any] = ...,
        scale: Optional[Any] = ...,
        asdecimal: Literal[False] = ...,
        **kw: Any,
    ) -> _NU: ...
    @overload
    def __new__(
        cls,
        precision: Optional[Any] = ...,
        scale: Optional[Any] = ...,
        *,
        asdecimal: Literal[True],
        **kw: Any,
    ) -> _FLOATValue[Decimal]: ...
    @overload
    def __new__(
        cls,
        precision: Optional[Any] = ...,
        scale: Optional[Any] = ...,
        asdecimal: bool = ...,
        **kw: Any,
    ) -> _FLOATValue[Any]: ...
    def bind_processor(self, dialect: Any) -> None: ...

class _FLOATValue(FLOAT, Generic[_NV]):
    def _typing_value(self) -> _NV: ...  # type: ignore[override]

class INTEGER(_IntegerType, sqltypes.INTEGER):
    def __init__(
        self, display_width: Optional[Any] = ..., **kw: Any
    ) -> None: ...

class BIGINT(_IntegerType, sqltypes.BIGINT):
    def __init__(
        self, display_width: Optional[Any] = ..., **kw: Any
    ) -> None: ...

class MEDIUMINT(_IntegerType):
    def __init__(
        self, display_width: Optional[Any] = ..., **kw: Any
    ) -> None: ...

class TINYINT(_IntegerType):
    def __init__(
        self, display_width: Optional[Any] = ..., **kw: Any
    ) -> None: ...

class SMALLINT(_IntegerType, sqltypes.SMALLINT):
    def __init__(
        self, display_width: Optional[Any] = ..., **kw: Any
    ) -> None: ...

class BIT(type_api.TypeEngine):
    length: Optional[int] = ...
    def __init__(self, length: Optional[Any] = ...) -> None: ...
    def result_processor(self, dialect: Any, coltype: Any): ...

class TIME(sqltypes.TIME):
    fsp: Optional[int] = ...
    def __init__(
        self, timezone: bool = ..., fsp: Optional[Any] = ...
    ) -> None: ...
    def result_processor(self, dialect: Any, coltype: Any): ...

class TIMESTAMP(sqltypes.TIMESTAMP):
    fsp: Optional[int] = ...
    def __init__(
        self, timezone: bool = ..., fsp: Optional[Any] = ...
    ) -> None: ...

class DATETIME(sqltypes.DATETIME):
    fsp: Optional[int] = ...
    def __init__(
        self, timezone: bool = ..., fsp: Optional[Any] = ...
    ) -> None: ...

class YEAR(type_api.TypeEngine):
    display_width: Optional[int] = ...
    def __init__(self, display_width: Optional[Any] = ...) -> None: ...

class TEXT(_StringType, sqltypes.TEXT):
    def __init__(self, length: Optional[Any] = ..., **kw: Any) -> None: ...

class TINYTEXT(_StringType):
    def __init__(self, **kwargs: Any) -> None: ...

class MEDIUMTEXT(_StringType):
    def __init__(self, **kwargs: Any) -> None: ...

class LONGTEXT(_StringType):
    def __init__(self, **kwargs: Any) -> None: ...

class VARCHAR(_StringType, sqltypes.VARCHAR):
    def __init__(self, length: Optional[Any] = ..., **kwargs: Any) -> None: ...

class CHAR(_StringType, sqltypes.CHAR):
    def __init__(self, length: Optional[Any] = ..., **kwargs: Any) -> None: ...

class NVARCHAR(_StringType, sqltypes.NVARCHAR):
    def __init__(self, length: Optional[Any] = ..., **kwargs: Any) -> None: ...

class NCHAR(_StringType, sqltypes.NCHAR):
    def __init__(self, length: Optional[Any] = ..., **kwargs: Any) -> None: ...

class TINYBLOB(sqltypes.TypingBinary): ...
class MEDIUMBLOB(sqltypes.TypingBinary): ...
class LONGBLOB(sqltypes.TypingBinary): ...

TypingStringType = _StringType
