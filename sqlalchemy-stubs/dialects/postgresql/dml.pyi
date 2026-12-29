from typing import Any
from typing import Dict
from typing import Iterable
from typing import Optional
from typing import TypeVar
from typing import Union

from . import ExcludeConstraint
from ... import Constraint
from ... import Index
from ... import util as util
from ...sql.base import ColumnCollection
from ...sql.base import ImmutableColumnCollection
from ...sql.dml import Insert as StandardInsert
from ...sql.elements import ClauseElement

_I = TypeVar("_I", bound=Insert)
# the constructor checks for a dict
_SetType = Union[Dict[Any, Any], ColumnCollection[Any]]
_IndexElements = Iterable[Union[str, ClauseElement]]
_Where = Union[str, ClauseElement]

class Insert(StandardInsert):
    stringify_dialect: str = ...
    @util.memoized_property
    def excluded(self) -> ImmutableColumnCollection[Any]: ...
    def on_conflict_do_update(
        self: _I,
        constraint: Optional[
            Union[str, Index, Constraint, ExcludeConstraint]
        ] = ...,
        index_elements: Optional[_IndexElements] = ...,
        index_where: Optional[_Where] = ...,
        set_: Optional[_SetType] = ...,
        where: Optional[_Where] = ...,
    ) -> _I: ...
    def on_conflict_do_nothing(
        self: _I,
        constraint: Optional[
            Union[str, Index, Constraint, ExcludeConstraint]
        ] = ...,
        index_elements: Optional[_IndexElements] = ...,
        index_where: Optional[_Where] = ...,
    ) -> _I: ...

insert = Insert

class OnConflictClause(ClauseElement):
    stringify_dialect: str = ...
    constraint_target: Any = ...
    inferred_target_elements: Any = ...
    inferred_target_whereclause: Any = ...
    def __init__(
        self,
        constraint: Optional[
            Union[str, Index, Constraint, ExcludeConstraint]
        ] = ...,
        index_elements: Optional[_IndexElements] = ...,
        index_where: Optional[_Where] = ...,
    ) -> None: ...

class OnConflictDoNothing(OnConflictClause):
    __visit_name__: str = ...

class OnConflictDoUpdate(OnConflictClause):
    __visit_name__: str = ...
    update_values_to_set: Any = ...
    update_whereclause: Any = ...
    def __init__(
        self,
        constraint: Optional[
            Union[str, Index, Constraint, ExcludeConstraint]
        ] = ...,
        index_elements: Optional[_IndexElements] = ...,
        index_where: Optional[_Where] = ...,
        set_: Optional[_SetType] = ...,
        where: Optional[_Where] = ...,
    ) -> None: ...
