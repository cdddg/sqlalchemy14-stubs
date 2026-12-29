from typing import Any
from typing import TypeVar

from ...sql import elements
from ...sql import sqltypes
from ...sql.base import Generative

_M = TypeVar("_M", bound=match)

class match(Generative, elements.BinaryExpression[sqltypes.NullType]):
    __visit_name__: str = ...
    inherit_cache: bool = ...
    def __init__(
        self,
        *cols: elements.ColumnElement[Any],
        against: Any,
        in_boolean_mode: bool = ...,
        in_natural_language_mode: bool = ...,
        with_query_expansion: bool = ...,
    ) -> None: ...
    def in_boolean_mode(self: _M) -> _M: ...
    def in_natural_language_mode(self: _M) -> _M: ...
    def with_query_expansion(self: _M) -> _M: ...
