"""`sqlalchemy/sqlalchemy2-stubs#171`: types of hybrid attributes."""

from typing import Any
from typing import Optional
from typing import TYPE_CHECKING

from sqlalchemy import and_
from sqlalchemy import case
from sqlalchemy import cast
from sqlalchemy import Column
from sqlalchemy import Float
from sqlalchemy import func
from sqlalchemy import Integer
from sqlalchemy import MetaData
from sqlalchemy import or_
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy import Table
from sqlalchemy.ext.hybrid import Comparator
from sqlalchemy.ext.hybrid import hybrid_method
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import registry
from sqlalchemy.orm import Session
from sqlalchemy.sql import ColumnElement
from typing_extensions import assert_type

reg: registry = registry()


class LowerComparator(Comparator):
    def operate(self, op: Any, *other: Any, **kwargs: Any) -> Any:
        lower = func.lower(self.expression)
        return op(lower, *[func.lower(o) for o in other], **kwargs)

    def starts(self, other: str) -> Any:
        return func.lower(self.expression).startswith(other.lower())


@reg.mapped
class Circle:
    __table__ = Table(
        "circle",
        MetaData(),
        Column("id", Integer, primary_key=True),
        Column("radius", Float),
        Column("name", String),
    )
    id: Mapped[int]
    radius: Mapped[Optional[float]]
    name: Mapped[Optional[str]]

    @hybrid_property
    def diameter(self) -> float:
        return (self.radius or 0) * 2

    def _get_area(self) -> Optional[float]:
        return self.radius and self.radius ** 2 * 3

    def _set_area(self, value: float) -> None:
        self.radius = (value / 3) ** 0.5

    def _del_area(self) -> None:
        self.radius = None

    def _area_expression(cls) -> "ColumnElement[Float]":
        return func.power(cls.radius, 2, type_=Float) * 3

    # the setter does not accept None
    area = hybrid_property(_get_area, _set_area, _del_area, _area_expression)
    same_area = (
        hybrid_property(_get_area)
        .setter(_set_area)
        .deleter(_del_area)
        .expression(_area_expression)
    )

    def _get_name(self) -> str:
        return (self.name or "").lower()

    def _name_comparator(cls) -> LowerComparator:
        return LowerComparator(cls.name)

    name_ci = hybrid_property(_get_name).comparator(_name_comparator)

    @hybrid_method
    def larger_than(self, size: float, *, factor: int = 1) -> bool:
        return self.diameter > size * factor


def test_property() -> None:
    circle = Circle()
    circle.radius = 2.0
    assert_type(circle.diameter, float)
    assert circle.diameter == 4.0


def area(circle: Circle) -> Optional[float]:
    assert_type(circle.area, Optional[float])
    assert_type(circle.same_area, Optional[float])
    assert circle.area == circle.same_area
    return circle.area


def test_property_with_arguments() -> None:
    circle = Circle()
    assert area(circle) is None
    circle.area = 12.0
    assert circle.radius == 2.0
    assert area(circle) == 12.0
    del circle.area
    assert circle.radius is None


def test_methods_keep_the_type() -> None:
    circle = Circle()
    circle.same_area = 12.0
    assert area(circle) == 12.0


def test_class() -> None:
    assert_type(Circle.area, "Mapped[Optional[float]]")
    assert_type(Circle.diameter, "Mapped[float]")
    stmt = select(Circle.area.label("a")).where(Circle.diameter > 1)
    assert "power(circle.radius" in str(stmt)
    assert "circle.radius" in str(Circle.larger_than(1.0))


def test_use_in_a_query() -> None:
    area = Circle.area
    condition = and_(area > 1, or_(area.is_(None), area.in_([1.0, 2.0])))
    stmt = (
        select(Circle.id, area, func.max(area), case((area > 1, 1), else_=0))
        .where(condition, area.between(1, 5), ~(area == 3))
        .group_by(area)
        .order_by(area.desc().nullslast(), area + 1)
    )
    assert "ORDER BY power(circle.radius" in str(stmt)
    query = Session().query(Circle.area).filter(Circle.area == 1)
    assert "power(circle.radius" in str(query.order_by(Circle.area))
    assert str(cast(Circle.area, Integer)).startswith("CAST(power(")


def test_comparator() -> None:
    expr = Circle.name_ci == "A"
    assert str(expr) == "lower(circle.name) = lower(:lower_1)"
    # a method that only exists in the comparator
    assert str(Circle.name_ci.starts("A")).startswith("lower(circle.name)")


def test_method() -> None:
    circle = Circle()
    circle.radius = 2.0
    assert_type(circle.larger_than(1.0), bool)
    assert_type(circle.larger_than(1.0, factor=5), bool)
    assert circle.larger_than(1.0) is True
    assert circle.larger_than(1.0, factor=5) is False


if TYPE_CHECKING:
    text: str = Circle().diameter  # E
    Circle().diameter.no_such_name  # E
    Circle().larger_than()  # E
    Circle().larger_than("a")  # E
    Circle().larger_than(1.0, no_such=1)  # E
    Circle.larger_than("a")  # E
    hybrid_property()  # E
    hybrid_property(1)  # E
