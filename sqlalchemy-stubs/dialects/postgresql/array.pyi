from typing import Any as _Any
from typing import Generic
from typing import List
from typing import Optional
from typing import overload
from typing import Type

from typing_extensions import Literal
from typing_extensions import TypeVar

from ... import types as sqltypes
from ... import util as util
from ..._typing import _HasItemValue
from ...sql import coercions as coercions
from ...sql import expression as expression
from ...sql import operators as operators
from ...sql import roles as roles

_T = TypeVar("_T", default=_Any)

def Any(
    other: _Any, arrexpr: _Any, operator: _Any = ...
) -> expression.ColumnElement[sqltypes.Boolean]: ...
def All(
    other: _Any, arrexpr: _Any, operator: _Any = ...
) -> expression.ColumnElement[sqltypes.Boolean]: ...

class array(expression.ClauseList, expression.ColumnElement):
    __visit_name__: str = ...
    stringify_dialect: str = ...
    type: _Any = ...
    def __init__(self, clauses: _Any, **kw: _Any) -> None: ...
    def self_group(self, against: Optional[_Any] = ...): ...

CONTAINS: _Any
CONTAINED_BY: _Any
OVERLAP: _Any

class ARRAY(sqltypes.ARRAY[_Any], Generic[_T]):
    # The base class is not ARRAY[_T], the mypy plugin takes the type from there
    # and does not know the arguments.
    def _typing_value(self) -> List[_T]: ...

    class Comparator(sqltypes.ARRAY.Comparator):
        def contains(  # type: ignore[override]
            self, other: _Any, **kwargs: _Any
        ) -> expression.ColumnElement[sqltypes.Boolean]: ...
        def contained_by(
            self, other: _Any
        ) -> expression.ColumnElement[sqltypes.Boolean]: ...
        def overlap(
            self, other: _Any
        ) -> expression.ColumnElement[sqltypes.Boolean]: ...

    comparator_factory: _Any = ...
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
        self: ARRAY[_Any],
        item_type: Type[sqltypes.TypeEngine[_Any]],
        as_tuple: bool,
        dimensions: Optional[int] = ...,
        zero_indexes: bool = ...,
    ) -> None: ...
    @overload
    def __init__(
        self: ARRAY[_Any],
        item_type: Type[sqltypes.TypeEngine[_Any]],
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
        self: ARRAY[_Any],
        item_type: sqltypes.TypeEngine[_Any],
        as_tuple: bool,
        dimensions: Optional[int] = ...,
        zero_indexes: bool = ...,
    ) -> None: ...
    @overload
    def __init__(
        self: ARRAY[_Any],
        item_type: sqltypes.TypeEngine[_Any],
        as_tuple: bool = ...,
        *,
        dimensions: Optional[int],
        zero_indexes: bool = ...,
    ) -> None: ...
    def bind_expression(self, bindvalue: _Any): ...
    def bind_processor(self, dialect: _Any): ...
    def result_processor(self, dialect: _Any, coltype: _Any): ...
