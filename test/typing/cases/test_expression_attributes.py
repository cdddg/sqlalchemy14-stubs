"""The attributes of SQL expressions and functions."""

from typing import Any
from typing import Callable
from typing import List
from typing import Mapping
from typing import Optional
from typing import Tuple
from typing import TYPE_CHECKING

from sqlalchemy import and_
from sqlalchemy import bindparam
from sqlalchemy import Boolean
from sqlalchemy import case
from sqlalchemy import Column
from sqlalchemy import column
from sqlalchemy import DateTime
from sqlalchemy import extract
from sqlalchemy import func
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import text
from sqlalchemy.sql import ColumnElement
from sqlalchemy.sql import operators
from sqlalchemy.sql import quoted_name
from sqlalchemy.sql.elements import BinaryExpression
from sqlalchemy.sql.elements import BindParameter
from sqlalchemy.sql.elements import BooleanClauseList
from sqlalchemy.sql.elements import ClauseList
from sqlalchemy.sql.elements import Extract
from sqlalchemy.sql.elements import Label
from sqlalchemy.sql.elements import TextClause
from sqlalchemy.sql.elements import UnaryExpression
from sqlalchemy.sql.functions import count
from sqlalchemy.sql.functions import FunctionElement
from sqlalchemy.sql.functions import GenericFunction
from typing_extensions import assert_type

ID = Column("id", Integer)
NAME = Column("name", String)


def test_binary_expression() -> None:
    expression = NAME.like("a%", escape="/")
    assert isinstance(expression, BinaryExpression)
    assert_type(expression.operator, "Callable[..., Any]")
    assert_type(expression.negate, "Optional[Callable[..., Any]]")
    assert_type(expression.modifiers, "Mapping[str, Any]")
    assert expression.operator is operators.like_op
    assert expression.operator.__name__ == "like_op"
    assert expression.modifiers["escape"] == "/"
    assert expression.left.name == "name" and expression.right.value == "a%"


def test_unary_expression() -> None:
    expression = ID.desc()
    assert isinstance(expression, UnaryExpression)
    assert_type(expression.operator, "Optional[Callable[..., Any]]")
    assert_type(expression.modifier, "Optional[Callable[..., Any]]")
    assert_type(expression.wraps_column_expression, bool)
    assert (
        expression.modifier is operators.desc_op
        and expression.operator is None
    )
    assert expression.element is ID


def test_clause_list() -> None:
    both = and_(ID == 1, NAME == "a")
    assert isinstance(both, BooleanClauseList)
    assert_type(both.clauses, "List[Any]")
    assert_type(both.operator, "Callable[..., Any]")
    assert_type(both.group, bool)
    assert_type(both.group_contents, bool)
    assert [clause.right.value for clause in both.clauses] == [1, "a"]
    assert both.operator is operators.and_


def test_bind_parameter() -> None:
    # without a type_
    parameter = bindparam("a", [1], expanding=True)
    assert_type(parameter, "BindParameter[Any]")
    assert_type(bindparam("a", 1, Integer), "BindParameter[Integer]")
    assert_type(bindparam("a", type_=Integer()), "BindParameter[Integer]")
    assert_type(bindparam("a", type_=None).key, str)
    assert_type(parameter.key, str)
    assert_type(parameter.expanding, bool)
    assert_type(parameter.isoutparam, bool)
    assert_type(parameter.literal_execute, bool)
    assert parameter.key == "a" and parameter.expanding
    assert isinstance(parameter.type, Integer)


def test_label_and_column() -> None:
    label = ID.label("a")
    assert isinstance(label, Label)
    assert_type(label.key, str)
    assert_type(label.anon_label, str)
    assert_type(label.anon_key_label, str)
    assert_type(column("a").key, str)
    assert label.key == "a" and column("a").key.upper() == "A"


def test_text() -> None:
    clause = text("SELECT :a")
    assert_type(clause.text, str)
    assert clause.text == "SELECT :a"
    selected = text("SELECT 1 AS a").columns(a=Integer)
    assert_type(selected.element, TextClause)
    assert_type(selected.positional, bool)
    assert selected.element.text == "SELECT 1 AS a"


def test_case() -> None:
    expression = case((ID == 1, "a"), else_="b")
    assert_type(expression.whens, "List[Tuple[Any, Any]]")
    assert_type(expression.value, "Optional[Any]")
    assert_type(expression.else_, "Optional[Any]")
    ((condition, result),) = expression.whens
    assert condition.right.value == 1 and result.value == "a"
    assert expression.value is None and expression.else_ is not None


def test_over() -> None:
    expression = func.sum(ID).over(partition_by=NAME, rows=(None, 0))
    assert_type(expression.partition_by, "Optional[ClauseList[Any]]")
    assert_type(expression.order_by, "Optional[ClauseList[Any]]")
    assert_type(expression.rows, "Optional[Tuple[Any, Any]]")
    assert_type(expression.range_, "Optional[Tuple[Any, Any]]")
    assert expression.partition_by is not None
    assert list(expression.partition_by.clauses) == [NAME]
    assert expression.order_by is None and expression.range_ is None


def test_extract() -> None:
    expression = extract("year", Column("a", DateTime))
    assert isinstance(expression, Extract)
    assert_type(expression.field, str)
    assert_type(expression.expr, "ColumnElement[Any]")
    assert expression.field == "year" and expression.expr.name == "a"


def test_filter() -> None:
    expression = func.count(ID).filter(ID > 1)
    assert_type(expression.criterion, "Optional[ColumnElement[Boolean]]")
    assert expression.criterion is not None


def test_function() -> None:
    function = func.a.b.c(1)
    assert_type(function.name, str)
    assert_type(function.packagenames, "Tuple[str, ...]")
    assert function.name == "c" and function.packagenames == ("a", "b")

    def element(function: "FunctionElement[Any]") -> None:
        assert_type(function.packagenames, "Tuple[str, ...]")
        assert function.packagenames == ()

    def generic(function: "GenericFunction[Any]") -> None:
        assert_type(function.packagenames, "Tuple[str, ...]")
        # Any, the element is a ClauseList
        assert len(function.clause_expr.element.clauses) == 1

    element(func.a())
    generic(count(ID))
    assert_type(func.a(1).column_valued("b").key, Any)


def test_names() -> None:
    assert_type(quoted_name("a", True).quote, "Optional[bool]")
    assert_type(operators.custom_op("->").opstring, str)
    assert quoted_name("a", None).quote is None


if TYPE_CHECKING:
    key: int = bindparam("a").key  # E
    wrong_type: "BindParameter[String]" = bindparam("a", type_=Integer)  # E
    text("a").text.uper()  # E
    clauses: str = BooleanClauseList().clauses  # E
    # can be None
    func.sum(ID).over().order_by.clauses  # E
