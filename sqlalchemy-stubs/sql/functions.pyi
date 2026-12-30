from typing import Any
from typing import Generic
from typing import Optional
from typing import overload
from typing import Sequence as _Sequence
from typing import Tuple
from typing import Type
from typing import TypeVar
from typing import Union

from typing_extensions import Never
from typing_extensions import Protocol

from . import functions as _functions
from . import roles
from . import sqltypes
from . import type_api
from .base import ColumnCollection
from .base import Executable
from .base import Generative
from .base import HasMemoized
from .elements import AsBoolean
from .elements import BinaryExpression
from .elements import ClauseElement
from .elements import ClauseList
from .elements import ColumnElement
from .elements import FunctionFilter
from .elements import Grouping
from .elements import NamedColumn
from .elements import Over
from .elements import TableValuedColumn
from .elements import WithinGroup
from .schema import Column
from .schema import Sequence
from .selectable import FromClause
from .selectable import Select
from .selectable import TableValuedAlias
from .visitors import TraversibleType
from .._typing import _HasPythonValue

_T = TypeVar("_T")
_T_co = TypeVar("_T_co", covariant=True)
_TE = TypeVar("_TE", bound=type_api.TypeEngine[Any])
_TE2 = TypeVar("_TE2", bound=type_api.TypeEngine[Any])
_FE = TypeVar("_FE", bound=FunctionElement[Any])

_OverByType = Union[ClauseElement, str, roles.OrderByRole]

def register_function(
    identifier: str, fn: Any, package: str = ...
) -> None: ...

class FunctionElement(  # type: ignore[misc]
    Executable, ColumnElement[_TE], FromClause, Generative, Generic[_TE]
):
    packagenames: Tuple[str, ...] = ...
    clause_expr: Any = ...
    def __init__(self, *clauses: Any, **kwargs: Any) -> None: ...
    @overload
    def scalar_table_valued(
        self, name: Any, type_: None = ...
    ) -> ScalarFunctionColumn[sqltypes.NullType]: ...
    @overload
    def scalar_table_valued(
        self, name: Any, type_: Union[_TE2, Type[_TE2]]
    ) -> ScalarFunctionColumn[_TE2]: ...
    def table_valued(self, *expr: Any, **kw: Any) -> TableValuedAlias: ...  # type: ignore[override]
    def column_valued(
        self, name: Optional[Any] = ..., joins_implicitly: bool = False
    ) -> TableValuedColumn[Any]: ...
    @property
    def columns(self) -> ColumnCollection[ColumnElement[Any]]: ...  # type: ignore[override]
    @HasMemoized.memoized_attribute
    def clauses(self) -> ClauseList[Any]: ...
    def over(
        self,
        partition_by: Optional[
            Union[_OverByType, _Sequence[_OverByType]]
        ] = ...,
        order_by: Optional[Union[_OverByType, _Sequence[_OverByType]]] = ...,
        rows: Optional[Any] = ...,
        range_: Optional[Any] = ...,
    ) -> Over[_TE]: ...
    def within_group(self, *order_by: Any) -> WithinGroup[_TE]: ...
    @overload
    def filter(self: _FE) -> _FE: ...
    @overload
    def filter(
        self, __criteria: Any, *criterion: Any
    ) -> FunctionFilter[_TE]: ...
    def as_comparison(
        self, left_index: int, right_index: int
    ) -> FunctionAsBinary: ...
    def within_group_type(
        self, within_group: Any
    ) -> Optional[type_api.TypeEngine[Any]]: ...
    def alias(  # type: ignore[override]
        self, name: Optional[Any] = ..., joins_implicitly: bool = ...
    ) -> TableValuedAlias: ...
    def select(self) -> Select: ...  # type: ignore[override]
    def scalar(self) -> Any: ...  # type: ignore[override]
    def execute(self) -> Any: ...  # type: ignore[override]
    def self_group(
        self: _FE, against: Optional[Any] = ...
    ) -> Union[_FE, Grouping[_TE], AsBoolean[_FE]]: ...

class FunctionAsBinary(BinaryExpression[sqltypes.Boolean]):
    sql_function: FunctionElement[Any] = ...
    left_index: int = ...
    right_index: int = ...
    operator: Any = ...
    type: sqltypes.Boolean = ...
    negate: Any = ...
    modifiers: Any = ...
    left: ClauseElement = ...
    right: ClauseElement = ...
    def __init__(
        self, fn: FunctionElement[Any], left_index: int, right_index: int
    ) -> None: ...

class ScalarFunctionColumn(NamedColumn[_TE]):
    __visit_name__: str = ...
    is_literal: bool = ...
    table: Any = ...
    fn: ClauseElement = ...
    name: str = ...
    type: _TE = ...  # type: ignore[assignment]
    @overload
    def __init__(
        self: ScalarFunctionColumn[sqltypes.NullType],
        fn: ClauseElement,
        name: str,
        type_: None = ...,
    ) -> None: ...
    @overload
    def __init__(
        self, fn: ClauseElement, name: str, type_: Union[_TE, Type[_TE]]
    ) -> None: ...

class _FunctionGenerator:
    opts: Any = ...
    def __init__(self, **opts: Any) -> None: ...
    def __getattr__(self, name: str) -> _FunctionGenerator: ...
    @overload
    def __call__(
        self, *c: Any, type_: None = ..., **kwargs: Any
    ) -> Function[sqltypes.NullType]: ...
    @overload
    def __call__(
        self, *c: Any, type_: Union[_TE, Type[_TE]], **kwargs: Any
    ) -> Function[_TE]: ...

class _GenericFunctionGenerator(_FunctionGenerator):
    # the names that are looked up in the registry of GenericFunction
    array_agg = _functions.array_agg
    char_length = _functions.char_length
    concat = _functions.concat
    count = _functions.count
    cume_dist = _functions.cume_dist
    current_date = _functions.current_date
    current_time = _functions.current_time
    current_timestamp = _functions.current_timestamp
    current_user = _functions.current_user
    dense_rank = _functions.dense_rank
    coalesce = _functions.coalesce
    localtime = _functions.localtime
    max = _functions.max
    min = _functions.min
    sum = _functions.sum
    localtimestamp = _functions.localtimestamp
    next_value = _functions.next_value
    now = _functions.now
    percent_rank = _functions.percent_rank
    rank = _functions.rank
    session_user = _functions.session_user
    sysdate = _functions.sysdate
    user = _functions.user
    # the SQL type depends on the arguments
    @property
    def cube(self) -> Type[_functions.cube[Any]]: ...
    @property
    def grouping_sets(self) -> Type[_functions.grouping_sets[Any]]: ...
    @property
    def mode(self) -> Type[_functions.mode[Any]]: ...
    @property
    def percentile_cont(self) -> Type[_functions.percentile_cont[Any]]: ...
    @property
    def percentile_disc(self) -> Type[_functions.percentile_disc[Any]]: ...
    @property
    def random(self) -> Type[_functions.random[Any]]: ...
    @property
    def rollup(self) -> Type[_functions.rollup[Any]]: ...

func: _GenericFunctionGenerator
modifier: _FunctionGenerator

class _TypeDescriptor(Protocol[_T_co]):
    @overload
    def __get__(self, instance: None, owner: Any) -> _T_co: ...
    @overload
    def __get__(self, instance: Function[_TE], owner: Any) -> _TE: ...

class Function(FunctionElement[_TE]):
    __visit_name__: str = ...
    type: _TypeDescriptor[sqltypes.NullType] = ...  # type: ignore[assignment]
    packagenames: Tuple[str, ...] = ...
    name: str = ...
    # only for the stubs, _typing_selected_value() uses it
    def _typing_sql_type(self) -> _TE: ...
    @overload
    def __init__(
        self: Function[sqltypes.NullType],
        name: Any,
        *clauses: Any,
        type_: None = ...,
        **kw: Any,
    ) -> None: ...
    @overload
    def __init__(
        self, name: Any, *clauses: Any, type_: Union[_TE, Type[_TE]], **kw: Any
    ) -> None: ...

class _HasSQLType(Protocol[_T_co]):
    def _typing_sql_type(self) -> _HasPythonValue[_T_co]: ...

class _GenericMeta(TraversibleType):
    def __init__(cls, clsname: Any, bases: Any, clsdict: Any) -> None: ...

class GenericFunction(Function[_TE], metaclass=_GenericMeta):
    coerce_arguments: bool = ...
    inherit_cache: bool = ...
    packagenames: Tuple[str, ...] = ...
    clause_expr: Any = ...
    # a subclass has a value: type = DateTime()
    type: _TE = ...  # type: ignore[assignment]
    @overload
    def __init__(
        self: GenericFunction[sqltypes.NullType],
        *args: Any,
        type_: None = ...,
        **kwargs: Any,
    ) -> None: ...
    @overload
    def __init__(
        self, *args: Any, type_: Union[_TE, Type[_TE]], **kwargs: Any
    ) -> None: ...
    # a subclass with its own type: class as_utc(GenericFunction[DateTime])
    @overload
    def __init__(
        self, *args: Any, type_: None = ..., **kwargs: Any
    ) -> None: ...

class next_value(GenericFunction[_TE]):
    type: _TypeDescriptor[sqltypes.Integer] = ...  # type: ignore[assignment]
    name: str = ...
    sequence: Sequence[_TE] = ...
    def __init__(self, seq: Sequence[_TE], **kw: Any) -> None: ...
    def compare(self, other: Any, **kw: Any) -> bool: ...

class AnsiFunction(GenericFunction[_TE]):
    inherit_cache: bool = ...

# The type is the one of the first argument that has a type.  It is only known
# when this is the first argument.
class ReturnTypeFromArgs(GenericFunction[_TE]):
    inherit_cache: bool = ...
    def __init__(self, *args: Any, **kwargs: Any) -> None: ...

class coalesce(ReturnTypeFromArgs[_TE]):
    inherit_cache: bool = ...
    @overload
    def __init__(
        self: coalesce[Any],
        __arg: ColumnElement[sqltypes.NullType],
        *args: Any,
        type_: None = ...,
        **kwargs: Any,
    ) -> None: ...
    # a column with nullable=False is never NULL, another one can be NULL
    @overload
    def __init__(
        self,
        __arg: ColumnElement[_TE],
        __other: Column[Any, Never],
        *args: Any,
        type_: None = ...,
        **kwargs: Any,
    ) -> None: ...
    @overload
    def __init__(
        self: coalesce[Any],
        __arg: Any,
        __other: Optional[ClauseElement],
        *args: Any,
        type_: None = ...,
        **kwargs: Any,
    ) -> None: ...
    @overload
    def __init__(
        self,
        __arg: ColumnElement[_TE],
        __default: Any,
        *args: Any,
        type_: None = ...,
        **kwargs: Any,
    ) -> None: ...
    @overload
    def __init__(
        self: coalesce[Any], *args: Any, type_: None = ..., **kwargs: Any
    ) -> None: ...
    @overload
    def __init__(
        self, *args: Any, type_: Union[_TE, Type[_TE]], **kwargs: Any
    ) -> None: ...
    def _typing_selected_value(self: _HasSQLType[_T]) -> _T: ...

# _typing_selected_value() is used by select().  The value of max(), min() and
# sum() is None when there are no rows.
class max(ReturnTypeFromArgs[_TE]):
    inherit_cache: bool = ...
    @overload
    def __init__(
        self: max[Any],
        __arg: ColumnElement[sqltypes.NullType],
        *args: Any,
        type_: None = ...,
        **kwargs: Any,
    ) -> None: ...
    @overload
    def __init__(
        self,
        __arg: ColumnElement[_TE],
        *args: Any,
        type_: None = ...,
        **kwargs: Any,
    ) -> None: ...
    @overload
    def __init__(
        self: max[Any], *args: Any, type_: None = ..., **kwargs: Any
    ) -> None: ...
    @overload
    def __init__(
        self, *args: Any, type_: Union[_TE, Type[_TE]], **kwargs: Any
    ) -> None: ...
    def _typing_selected_value(self: _HasSQLType[_T]) -> Optional[_T]: ...

class min(ReturnTypeFromArgs[_TE]):
    inherit_cache: bool = ...
    @overload
    def __init__(
        self: min[Any],
        __arg: ColumnElement[sqltypes.NullType],
        *args: Any,
        type_: None = ...,
        **kwargs: Any,
    ) -> None: ...
    @overload
    def __init__(
        self,
        __arg: ColumnElement[_TE],
        *args: Any,
        type_: None = ...,
        **kwargs: Any,
    ) -> None: ...
    @overload
    def __init__(
        self: min[Any], *args: Any, type_: None = ..., **kwargs: Any
    ) -> None: ...
    @overload
    def __init__(
        self, *args: Any, type_: Union[_TE, Type[_TE]], **kwargs: Any
    ) -> None: ...
    def _typing_selected_value(self: _HasSQLType[_T]) -> Optional[_T]: ...

class sum(ReturnTypeFromArgs[_TE]):
    inherit_cache: bool = ...
    @overload
    def __init__(
        self: sum[Any],
        __arg: ColumnElement[sqltypes.NullType],
        *args: Any,
        type_: None = ...,
        **kwargs: Any,
    ) -> None: ...
    @overload
    def __init__(
        self,
        __arg: ColumnElement[_TE],
        *args: Any,
        type_: None = ...,
        **kwargs: Any,
    ) -> None: ...
    @overload
    def __init__(
        self: sum[Any], *args: Any, type_: None = ..., **kwargs: Any
    ) -> None: ...
    @overload
    def __init__(
        self, *args: Any, type_: Union[_TE, Type[_TE]], **kwargs: Any
    ) -> None: ...
    def _typing_selected_value(self: _HasSQLType[_T]) -> Optional[_T]: ...

class now(GenericFunction[_TE]):
    type: _TypeDescriptor[Type[sqltypes.DateTime]] = ...  # type: ignore[assignment]
    inherit_cache: bool = ...
    @overload
    def __init__(
        self: now[sqltypes.DateTime],
        *args: Any,
        type_: None = ...,
        **kwargs: Any,
    ) -> None: ...
    @overload
    def __init__(
        self, *args: Any, type_: Union[_TE, Type[_TE]], **kwargs: Any
    ) -> None: ...

class concat(GenericFunction[_TE]):
    type: _TypeDescriptor[Type[sqltypes.String]] = ...  # type: ignore[assignment]
    inherit_cache: bool = ...
    @overload
    def __init__(
        self: concat[sqltypes.String],
        *args: Any,
        type_: None = ...,
        **kwargs: Any,
    ) -> None: ...
    @overload
    def __init__(
        self, *args: Any, type_: Union[_TE, Type[_TE]], **kwargs: Any
    ) -> None: ...

class char_length(GenericFunction[_TE]):
    type: _TypeDescriptor[Type[sqltypes.Integer]] = ...  # type: ignore[assignment]
    inherit_cache: bool = ...
    @overload
    def __init__(
        self: char_length[sqltypes.Integer],
        arg: Any,
        type_: None = ...,
        **kwargs: Any,
    ) -> None: ...
    @overload
    def __init__(
        self, arg: Any, type_: Union[_TE, Type[_TE]], **kwargs: Any
    ) -> None: ...

class random(GenericFunction[_TE]):
    inherit_cache: bool = ...

class count(GenericFunction[_TE]):
    type: _TypeDescriptor[Type[sqltypes.Integer]] = ...  # type: ignore[assignment]
    inherit_cache: bool = ...
    @overload
    def __init__(
        self: count[sqltypes.Integer],
        expression: Optional[Any] = ...,
        *,
        type_: None = ...,
        **kwargs: Any,
    ) -> None: ...
    @overload
    def __init__(
        self,
        expression: Optional[Any] = ...,
        *,
        type_: Union[_TE, Type[_TE]],
        **kwargs: Any,
    ) -> None: ...
    def _typing_selected_value(self: _HasSQLType[_T]) -> _T: ...

class current_date(AnsiFunction[_TE]):
    type: _TypeDescriptor[Type[sqltypes.Date]] = ...  # type: ignore[assignment]
    inherit_cache: bool = ...
    @overload
    def __init__(
        self: current_date[sqltypes.Date],
        *args: Any,
        type_: None = ...,
        **kwargs: Any,
    ) -> None: ...
    @overload
    def __init__(
        self, *args: Any, type_: Union[_TE, Type[_TE]], **kwargs: Any
    ) -> None: ...

class current_time(AnsiFunction[_TE]):
    type: _TypeDescriptor[Type[sqltypes.Time]] = ...  # type: ignore[assignment]
    inherit_cache: bool = ...
    @overload
    def __init__(
        self: current_time[sqltypes.Time],
        *args: Any,
        type_: None = ...,
        **kwargs: Any,
    ) -> None: ...
    @overload
    def __init__(
        self, *args: Any, type_: Union[_TE, Type[_TE]], **kwargs: Any
    ) -> None: ...

class current_timestamp(AnsiFunction[_TE]):
    type: _TypeDescriptor[Type[sqltypes.DateTime]] = ...  # type: ignore[assignment]
    inherit_cache: bool = ...
    @overload
    def __init__(
        self: current_timestamp[sqltypes.DateTime],
        *args: Any,
        type_: None = ...,
        **kwargs: Any,
    ) -> None: ...
    @overload
    def __init__(
        self, *args: Any, type_: Union[_TE, Type[_TE]], **kwargs: Any
    ) -> None: ...

class current_user(AnsiFunction[_TE]):
    type: _TypeDescriptor[Type[sqltypes.String]] = ...  # type: ignore[assignment]
    inherit_cache: bool = ...
    @overload
    def __init__(
        self: current_user[sqltypes.String],
        *args: Any,
        type_: None = ...,
        **kwargs: Any,
    ) -> None: ...
    @overload
    def __init__(
        self, *args: Any, type_: Union[_TE, Type[_TE]], **kwargs: Any
    ) -> None: ...

class localtime(AnsiFunction[_TE]):
    type: _TypeDescriptor[Type[sqltypes.DateTime]] = ...  # type: ignore[assignment]
    inherit_cache: bool = ...
    @overload
    def __init__(
        self: localtime[sqltypes.DateTime],
        *args: Any,
        type_: None = ...,
        **kwargs: Any,
    ) -> None: ...
    @overload
    def __init__(
        self, *args: Any, type_: Union[_TE, Type[_TE]], **kwargs: Any
    ) -> None: ...

class localtimestamp(AnsiFunction[_TE]):
    type: _TypeDescriptor[Type[sqltypes.DateTime]] = ...  # type: ignore[assignment]
    inherit_cache: bool = ...
    @overload
    def __init__(
        self: localtimestamp[sqltypes.DateTime],
        *args: Any,
        type_: None = ...,
        **kwargs: Any,
    ) -> None: ...
    @overload
    def __init__(
        self, *args: Any, type_: Union[_TE, Type[_TE]], **kwargs: Any
    ) -> None: ...

class session_user(AnsiFunction[_TE]):
    type: _TypeDescriptor[Type[sqltypes.String]] = ...  # type: ignore[assignment]
    inherit_cache: bool = ...
    @overload
    def __init__(
        self: session_user[sqltypes.String],
        *args: Any,
        type_: None = ...,
        **kwargs: Any,
    ) -> None: ...
    @overload
    def __init__(
        self, *args: Any, type_: Union[_TE, Type[_TE]], **kwargs: Any
    ) -> None: ...

class sysdate(AnsiFunction[_TE]):
    type: _TypeDescriptor[Type[sqltypes.DateTime]] = ...  # type: ignore[assignment]
    inherit_cache: bool = ...
    @overload
    def __init__(
        self: sysdate[sqltypes.DateTime],
        *args: Any,
        type_: None = ...,
        **kwargs: Any,
    ) -> None: ...
    @overload
    def __init__(
        self, *args: Any, type_: Union[_TE, Type[_TE]], **kwargs: Any
    ) -> None: ...

class user(AnsiFunction[_TE]):
    type: _TypeDescriptor[Type[sqltypes.String]] = ...  # type: ignore[assignment]
    inherit_cache: bool = ...
    @overload
    def __init__(
        self: user[sqltypes.String],
        *args: Any,
        type_: None = ...,
        **kwargs: Any,
    ) -> None: ...
    @overload
    def __init__(
        self, *args: Any, type_: Union[_TE, Type[_TE]], **kwargs: Any
    ) -> None: ...

class array_agg(GenericFunction[_TE]):
    type: _TypeDescriptor[Type[sqltypes.ARRAY[Any]]] = ...  # type: ignore[assignment]
    inherit_cache: bool = ...
    @overload
    def __init__(
        self: array_agg[sqltypes.ARRAY[Any]],
        *args: Any,
        type_: None = ...,
        **kwargs: Any,
    ) -> None: ...
    @overload
    def __init__(
        self, *args: Any, type_: Union[_TE, Type[_TE]], **kwargs: Any
    ) -> None: ...

class OrderedSetAgg(GenericFunction[_TE]):
    array_for_multi_clause: bool = ...
    inherit_cache: bool = ...
    def within_group_type(
        self, within_group: Any
    ) -> type_api.TypeEngine[Any]: ...

class mode(OrderedSetAgg[_TE]):
    inherit_cache: bool = ...

class percentile_cont(OrderedSetAgg[_TE]):
    array_for_multi_clause: bool = ...
    inherit_cache: bool = ...

class percentile_disc(OrderedSetAgg[_TE]):
    array_for_multi_clause: bool = ...
    inherit_cache: bool = ...

class rank(GenericFunction[_TE]):
    type: _TypeDescriptor[sqltypes.Integer] = ...  # type: ignore[assignment]
    inherit_cache: bool = ...
    @overload
    def __init__(
        self: rank[sqltypes.Integer],
        *args: Any,
        type_: None = ...,
        **kwargs: Any,
    ) -> None: ...
    @overload
    def __init__(
        self, *args: Any, type_: Union[_TE, Type[_TE]], **kwargs: Any
    ) -> None: ...

class dense_rank(GenericFunction[_TE]):
    type: _TypeDescriptor[sqltypes.Integer] = ...  # type: ignore[assignment]
    inherit_cache: bool = ...
    @overload
    def __init__(
        self: dense_rank[sqltypes.Integer],
        *args: Any,
        type_: None = ...,
        **kwargs: Any,
    ) -> None: ...
    @overload
    def __init__(
        self, *args: Any, type_: Union[_TE, Type[_TE]], **kwargs: Any
    ) -> None: ...

class percent_rank(GenericFunction[_TE]):
    type: _TypeDescriptor[sqltypes.Numeric] = ...  # type: ignore[assignment]
    inherit_cache: bool = ...
    @overload
    def __init__(
        self: percent_rank[sqltypes.Numeric],
        *args: Any,
        type_: None = ...,
        **kwargs: Any,
    ) -> None: ...
    @overload
    def __init__(
        self, *args: Any, type_: Union[_TE, Type[_TE]], **kwargs: Any
    ) -> None: ...

class cume_dist(GenericFunction[_TE]):
    type: _TypeDescriptor[sqltypes.Numeric] = ...  # type: ignore[assignment]
    inherit_cache: bool = ...
    @overload
    def __init__(
        self: cume_dist[sqltypes.Numeric],
        *args: Any,
        type_: None = ...,
        **kwargs: Any,
    ) -> None: ...
    @overload
    def __init__(
        self, *args: Any, type_: Union[_TE, Type[_TE]], **kwargs: Any
    ) -> None: ...

class cube(GenericFunction[_TE]):
    inherit_cache: bool = ...

class rollup(GenericFunction[_TE]):
    inherit_cache: bool = ...

class grouping_sets(GenericFunction[_TE]):
    inherit_cache: bool = ...
