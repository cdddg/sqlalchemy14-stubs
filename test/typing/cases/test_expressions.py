"""The functions that make a SQL expression."""

from typing import Any
from typing import Dict
from typing import List
from typing import Set
from typing import TYPE_CHECKING

from sqlalchemy import all_
from sqlalchemy import and_
from sqlalchemy import any_
from sqlalchemy import between
from sqlalchemy import bindparam
from sqlalchemy import Boolean
from sqlalchemy import case
from sqlalchemy import cast
from sqlalchemy import collate
from sqlalchemy import Column
from sqlalchemy import column
from sqlalchemy import create_engine
from sqlalchemy import DateTime
from sqlalchemy import distinct
from sqlalchemy import extract
from sqlalchemy import false
from sqlalchemy import ForeignKey
from sqlalchemy import func
from sqlalchemy import funcfilter
from sqlalchemy import Integer
from sqlalchemy import literal
from sqlalchemy import literal_column
from sqlalchemy import null
from sqlalchemy import outparam
from sqlalchemy import over
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy import true
from sqlalchemy import tuple_
from sqlalchemy import type_coerce
from sqlalchemy import within_group
from sqlalchemy.sql import ClauseElement
from sqlalchemy.sql import ColumnElement
from sqlalchemy.sql import False_
from sqlalchemy.sql import Select
from sqlalchemy.sql import True_
from sqlalchemy.sql.base import ImmutableColumnCollection
from sqlalchemy.sql.compiler import SQLCompiler
from sqlalchemy.sql.elements import BinaryExpression
from sqlalchemy.sql.elements import BindParameter
from sqlalchemy.sql.elements import BooleanClauseList
from sqlalchemy.sql.elements import Case
from sqlalchemy.sql.elements import Cast
from sqlalchemy.sql.elements import ClauseList
from sqlalchemy.sql.elements import CollectionAggregate
from sqlalchemy.sql.elements import ColumnClause
from sqlalchemy.sql.elements import Extract
from sqlalchemy.sql.elements import FunctionFilter
from sqlalchemy.sql.elements import Label
from sqlalchemy.sql.elements import Null
from sqlalchemy.sql.elements import Over
from sqlalchemy.sql.elements import quoted_name
from sqlalchemy.sql.elements import TableValuedColumn
from sqlalchemy.sql.elements import Tuple
from sqlalchemy.sql.elements import TypeCoerce
from sqlalchemy.sql.elements import UnaryExpression
from sqlalchemy.sql.elements import WithinGroup
from sqlalchemy.sql.functions import count
from sqlalchemy.sql.functions import Function
from sqlalchemy.sql.functions import FunctionAsBinary
from sqlalchemy.sql.functions import now
from sqlalchemy.sql.functions import ScalarFunctionColumn
from sqlalchemy.sql.selectable import TableValuedAlias
from sqlalchemy.sql.sqltypes import NullType
from sqlalchemy.sql.type_api import TypeEngine
from typing_extensions import assert_type

ID = Column("id", Integer)
NAME = Column("name", String(10))


def scalar(expression: Any) -> Any:
    with create_engine("sqlite://").connect() as connection:
        return connection.execute(select(expression)).scalar()


def test_values() -> None:
    assert_type(literal("a"), "BindParameter[TypeEngine[str]]")
    assert_type(literal(1, Integer), "BindParameter[Integer]")
    assert_type(literal(None, type_=String()), "BindParameter[String]")
    assert_type(literal_column("1"), "ColumnClause[NullType]")
    assert_type(literal_column("1", Integer), "ColumnClause[Integer]")
    assert_type(bindparam("a", 1).value, Any)
    assert_type(bindparam("a", type_=Integer), "BindParameter[Integer]")
    assert_type(outparam("a", Integer), "BindParameter[Integer]")
    assert_type(null(), Null)
    assert_type(true(), True_)
    assert_type(false(), False_)
    assert scalar(literal("a")) == "a"
    assert scalar(literal_column("1 + 1", Integer)) == 2
    assert scalar(null()) is None


def test_casts() -> None:
    assert_type(cast(ID, String), "Cast[String]")
    assert_type(cast(ID, String(10)), "Cast[String]")
    assert_type(type_coerce(ID, String), "TypeCoerce[String]")
    assert_type(collate(NAME, "NOCASE"), "BinaryExpression[String]")
    assert_type(collate("a", "NOCASE"), "BinaryExpression[String]")
    assert_type(between(ID, 1, 2, symmetric=True), "BinaryExpression[Boolean]")
    assert_type(extract("year", func.now()), Extract)
    assert scalar(cast(literal(1), String)) == "1"
    assert scalar(between(literal(1), 1, 2))


def test_case() -> None:
    # a variable needs no annotation
    first = case((ID == 1, "a"), else_="b")
    assert_type(first, "Case[Any]")
    text: "Case[String]" = case((ID == 1, "a"), else_="b")
    assert isinstance(text, Case)
    assert_type(case((ID == 1, "a"), (ID == 2, "b"), else_="c"), "Case[Any]")
    assert_type(case({1: "a", 2: "b"}, value=ID, else_="c"), "Case[Any]")
    assert scalar(case((literal(1) == 1, "a"), else_="b")) == "a"
    assert scalar(case({1: "a"}, value=literal(2), else_="b")) == "b"


def test_other() -> None:
    assert_type(distinct(ID), "UnaryExpression[Integer]")
    assert_type(distinct("a"), "UnaryExpression[Any]")
    assert_type(func.count(distinct(ID)), "count[Integer]")
    assert isinstance(tuple_(ID, NAME), Tuple)
    assert_type(tuple_(ID, NAME).in_([(1, "a")]), "ColumnElement[Boolean]")
    assert_type(
        any_(select(ID).scalar_subquery()), "CollectionAggregate[NullType]"
    )
    assert_type(
        all_(select(ID).scalar_subquery()), "CollectionAggregate[NullType]"
    )
    assert_type(column("a", Integer), "ColumnClause[Integer]")
    assert_type(column("a"), "ColumnClause[NullType]")
    assert_type(quoted_name("a", quote=True), quoted_name)
    assert str(any_(select(ID).scalar_subquery())).startswith("ANY")


def test_label() -> None:
    label = ID.label("a")
    assert_type(label, "Label[Integer]")
    assert_type(label.name, str)
    assert_type(label.type, Integer)
    assert_type(label.element, ClauseElement)
    assert_type(label.foreign_keys, "Set[ForeignKey]")
    assert_type(label > 1, "ColumnElement[Boolean]")
    assert_type(label.desc(), "ColumnElement[NullType]")
    assert label.element is ID and label.name == "a"


def test_compare_and_compile() -> None:
    where = ID == 1
    assert_type(where.compare(ID == 1), bool)
    assert_type(where.left, Any)
    assert_type(where.right, Any)
    assert_type(where.operator, Any)
    assert_type(where.params(a=2), "ColumnElement[Boolean]")
    assert_type(where.unique_params(a=2), "ColumnElement[Boolean]")
    assert_type(where.compile(), SQLCompiler)
    assert_type(where.compile().params, "Dict[str, Any]")
    assert_type(where.compile().string, str)
    assert where.compare(ID == 1) and not where.compare(ID == 2)
    assert where.compile().params == {"id_1": 1}
    same = ID == bindparam("a", 1)
    assert same.params(a=2).compile().params == {"a": 2}
    compiled = where.compile(compile_kwargs={"literal_binds": True})
    assert str(compiled) == "id = 1"


def test_clause_list() -> None:
    clause = and_(ID == 1, ID == 2)
    assert_type(clause, "BooleanClauseList[ColumnElement[Boolean]]")
    assert_type(clause.clauses, "List[Any]")
    assert_type(len(clause), int)
    assert_type(list(clause), "List[ColumnElement[Boolean]]")
    assert len(clause) == 2


def test_functions() -> None:
    number = func.count(ID)
    assert_type(number, "count[Integer]")
    assert_type(number.type, Integer)
    assert_type(number.over(partition_by=ID, order_by=NAME), "Over[Integer]")
    assert_type(over(number, order_by=ID, rows=(None, 0)), "Over[Integer]")
    assert_type(number.filter(ID > 1), "FunctionFilter[Integer]")
    assert_type(number.filter(ID > 1).over(), "Over[Integer]")
    assert_type(number.filter(), "count[Integer]")
    assert_type(number.label("a"), "Label[Integer]")
    assert_type(number.select(), "Select[Any]")
    assert_type(number.alias("a"), TableValuedAlias)
    assert_type(number.clauses, "ClauseList[Any]")
    assert_type(func.percentile_cont(0.5).within_group(ID), "WithinGroup[Any]")
    assert_type(func.percentile_cont(0.5).within_group(ID).over(), "Over[Any]")
    assert_type(
        within_group(func.percentile_cont(0.5), ID),
        "WithinGroup[TypeEngine[Any]]",
    )
    assert_type(funcfilter(number, ID > 1), "FunctionFilter[Integer]")
    assert_type(func.now(), "now[DateTime]")
    assert_type(func.lower("A"), "Function[NullType]")
    assert_type(func.lower("A", type_=String), "Function[String]")
    assert_type(func.lower("A", type_=String).type, String)
    assert_type(func.instr("ab", "b").as_comparison(1, 2), FunctionAsBinary)
    assert scalar(func.lower("A", type_=String)) == "a"
    assert str(number.over(order_by=ID)) == "count(id) OVER (ORDER BY id)"


def test_table_valued() -> None:
    each = func.json_each("[1, 2]").table_valued("key", "value", name="a")
    assert_type(each, TableValuedAlias)
    assert_type(each.c, "ImmutableColumnCollection[ColumnElement[Any]]")
    assert_type(each.c.value, "ColumnElement[Any]")
    assert_type(each.alias("b"), TableValuedAlias)
    assert_type(each.lateral("b"), TableValuedAlias)
    assert_type(each.render_derived(), TableValuedAlias)
    assert_type(each.column, "TableValuedColumn[Any]")
    assert_type(
        func.json_each("[1]").column_valued("a"), "TableValuedColumn[Any]"
    )
    assert_type(
        func.json_each("[1]").scalar_table_valued("a"),
        "ScalarFunctionColumn[NullType]",
    )
    with create_engine("sqlite://").connect() as connection:
        values = connection.execute(select(each.c.value)).scalars().all()
    assert values == [1, 2]


if TYPE_CHECKING:
    cast(ID)  # E
    literal()  # E
    func.count(ID).over(wrong=1)  # E
    conditions = [ID == 1]
    conditions.append(cast(ID, Integer))  # E
