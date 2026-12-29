"""`sqlalchemy/sqlalchemy2-stubs#187`: public names that are defined in
another module."""

from typing import TYPE_CHECKING

import sqlalchemy
from sqlalchemy import TupleType
from sqlalchemy.engine import FilterResult
from sqlalchemy.engine import ResultProxy
from sqlalchemy.future import Select as FutureSelect
from sqlalchemy.orm import AttributeEvents
from sqlalchemy.orm import InstanceEvents
from sqlalchemy.orm import InstrumentationEvents
from sqlalchemy.orm import MapperEvents
from sqlalchemy.orm import QueryEvents
from sqlalchemy.orm import SessionEvents
from sqlalchemy.orm import UserDefinedOption
from sqlalchemy.sql import elements
from sqlalchemy.sql import functions
from sqlalchemy.sql import selectable
from sqlalchemy.sql import sqltypes
from sqlalchemy.sql.expression import Alias
from sqlalchemy.sql.expression import AliasedReturnsRows
from sqlalchemy.sql.expression import BinaryExpression
from sqlalchemy.sql.expression import BindParameter
from sqlalchemy.sql.expression import BooleanClauseList
from sqlalchemy.sql.expression import CacheKey
from sqlalchemy.sql.expression import Case
from sqlalchemy.sql.expression import Cast
from sqlalchemy.sql.expression import ClauseElement
from sqlalchemy.sql.expression import ClauseList
from sqlalchemy.sql.expression import CollectionAggregate
from sqlalchemy.sql.expression import ColumnClause
from sqlalchemy.sql.expression import ColumnCollection
from sqlalchemy.sql.expression import ColumnElement
from sqlalchemy.sql.expression import ColumnOperators
from sqlalchemy.sql.expression import CompoundSelect
from sqlalchemy.sql.expression import CTE
from sqlalchemy.sql.expression import Delete
from sqlalchemy.sql.expression import Executable
from sqlalchemy.sql.expression import Exists
from sqlalchemy.sql.expression import Extract
from sqlalchemy.sql.expression import False_
from sqlalchemy.sql.expression import FromClause
from sqlalchemy.sql.expression import FromGrouping
from sqlalchemy.sql.expression import Function
from sqlalchemy.sql.expression import FunctionElement
from sqlalchemy.sql.expression import FunctionFilter
from sqlalchemy.sql.expression import GenerativeSelect
from sqlalchemy.sql.expression import Grouping
from sqlalchemy.sql.expression import HasCTE
from sqlalchemy.sql.expression import HasPrefixes
from sqlalchemy.sql.expression import HasSuffixes
from sqlalchemy.sql.expression import Insert
from sqlalchemy.sql.expression import Join
from sqlalchemy.sql.expression import Label
from sqlalchemy.sql.expression import LABEL_STYLE_DEFAULT
from sqlalchemy.sql.expression import LABEL_STYLE_DISAMBIGUATE_ONLY
from sqlalchemy.sql.expression import LABEL_STYLE_NONE
from sqlalchemy.sql.expression import LABEL_STYLE_TABLENAME_PLUS_COL
from sqlalchemy.sql.expression import LambdaElement
from sqlalchemy.sql.expression import Lateral
from sqlalchemy.sql.expression import Null
from sqlalchemy.sql.expression import Operators
from sqlalchemy.sql.expression import Over
from sqlalchemy.sql.expression import PARSE_AUTOCOMMIT
from sqlalchemy.sql.expression import ReleaseSavepointClause
from sqlalchemy.sql.expression import ReturnsRows
from sqlalchemy.sql.expression import RollbackToSavepointClause
from sqlalchemy.sql.expression import SavepointClause
from sqlalchemy.sql.expression import ScalarSelect
from sqlalchemy.sql.expression import Select
from sqlalchemy.sql.expression import Selectable
from sqlalchemy.sql.expression import SelectBase
from sqlalchemy.sql.expression import StatementLambdaElement
from sqlalchemy.sql.expression import Subquery
from sqlalchemy.sql.expression import TableClause
from sqlalchemy.sql.expression import TableSample
from sqlalchemy.sql.expression import TableValuedAlias
from sqlalchemy.sql.expression import TextAsFrom
from sqlalchemy.sql.expression import TextClause
from sqlalchemy.sql.expression import TextualSelect
from sqlalchemy.sql.expression import True_
from sqlalchemy.sql.expression import Tuple
from sqlalchemy.sql.expression import TypeClause
from sqlalchemy.sql.expression import TypeCoerce
from sqlalchemy.sql.expression import UnaryExpression
from sqlalchemy.sql.expression import Update
from sqlalchemy.sql.expression import UpdateBase
from sqlalchemy.sql.expression import Values
from sqlalchemy.sql.expression import ValuesBase
from sqlalchemy.sql.expression import Visitable
from sqlalchemy.sql.expression import WithinGroup
from typing_extensions import assert_type


def test_attribute_of_module() -> None:
    assert sqlalchemy.sql.expression.ColumnClause is elements.ColumnClause
    assert sqlalchemy.sql.expression.Executable is Executable


def test_same_class() -> None:
    assert ColumnClause is elements.ColumnClause
    assert FunctionElement is functions.FunctionElement
    assert Tuple is elements.Tuple
    assert ScalarSelect is selectable.ScalarSelect
    assert FutureSelect is Select
    assert TupleType is sqltypes.TupleType


def test_annotation() -> None:
    def name(column: "ColumnClause[sqltypes.Integer]") -> str:
        return str(column)

    column = ColumnClause("a", sqltypes.Integer())
    assert_type(column, "ColumnClause[sqltypes.Integer]")
    assert name(column) == "a"


def test_expression_names() -> None:
    for item in (
        Alias,
        AliasedReturnsRows,
        BinaryExpression,
        BindParameter,
        BooleanClauseList,
        CacheKey,
        Case,
        Cast,
        ClauseElement,
        ClauseList,
        CollectionAggregate,
        ColumnClause,
        ColumnCollection,
        ColumnElement,
        ColumnOperators,
        CompoundSelect,
        CTE,
        Delete,
        Executable,
        Exists,
        Extract,
        False_,
        FromClause,
        FromGrouping,
        Function,
        FunctionElement,
        FunctionFilter,
        GenerativeSelect,
        Grouping,
        HasCTE,
        HasPrefixes,
        HasSuffixes,
        Insert,
        Join,
        Label,
        LambdaElement,
        Lateral,
        Null,
        Operators,
        Over,
        ReleaseSavepointClause,
        ReturnsRows,
        RollbackToSavepointClause,
        SavepointClause,
        ScalarSelect,
        Select,
        Selectable,
        SelectBase,
        StatementLambdaElement,
        Subquery,
        TableClause,
        TableSample,
        TableValuedAlias,
        TextAsFrom,
        TextClause,
        TextualSelect,
        True_,
        Tuple,
        TypeClause,
        TypeCoerce,
        UnaryExpression,
        Update,
        UpdateBase,
        Values,
        ValuesBase,
        Visitable,
        WithinGroup,
    ):
        assert isinstance(item, type)
    for symbol in (
        LABEL_STYLE_DEFAULT,
        LABEL_STYLE_DISAMBIGUATE_ONLY,
        LABEL_STYLE_NONE,
        LABEL_STYLE_TABLENAME_PLUS_COL,
        PARSE_AUTOCOMMIT,
    ):
        assert not isinstance(symbol, type)
    assert str(PARSE_AUTOCOMMIT) == "symbol('PARSE_AUTOCOMMIT')"


def test_other_packages() -> None:
    for item in (
        AttributeEvents,
        FilterResult,
        InstanceEvents,
        InstrumentationEvents,
        MapperEvents,
        QueryEvents,
        ResultProxy,
        SessionEvents,
        UserDefinedOption,
    ):
        assert isinstance(item, type)


if TYPE_CHECKING:
    from sqlalchemy.sql.expression import NoSuchName  # E

    sqlalchemy.sql.expression.NoSuchName  # E
    ColumnClause(1)  # E
