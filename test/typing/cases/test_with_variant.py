"""The value of with_variant() is the one of the first type."""

from decimal import Decimal
import enum
from typing import Any
from typing import List
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import Enum
from sqlalchemy import Integer
from sqlalchemy import JSON
from sqlalchemy import MetaData
from sqlalchemy import Numeric
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy import Table
from sqlalchemy.dialects.mysql import TINYINT
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.dialects.postgresql import JSONB
from typing_extensions import assert_type


class Color(enum.Enum):
    red = 1


class Values:
    data = Column(JSON().with_variant(JSONB(), "postgresql"), nullable=False)
    color = Column(
        Enum(Color).with_variant(String(10), "mysql"), nullable=False
    )
    price = Column(
        Numeric(10, 2).with_variant(String(12), "mysql"), nullable=False
    )
    tags = Column(ARRAY(String).with_variant(JSON, "sqlite"), nullable=False)
    count = Column(
        Integer()
        .with_variant(TINYINT, "mysql")
        .with_variant(String(3), "sqlite"),
        nullable=False,
    )


def check(values: Values) -> None:
    assert_type(values.data["x"], Any)
    assert_type(values.color, Color)
    assert_type(values.price, Decimal)
    assert_type(values.tags, List[str])
    assert_type(values.count, int)


def test_value() -> None:
    data = Column("data", JSON().with_variant(JSONB(), "postgresql"))
    color = Column("color", Enum(Color).with_variant(String(10), "mysql"))
    item = Table("item", MetaData(), data, color)
    engine = create_engine("sqlite://")
    with engine.connect() as connection:
        item.create(connection)
        row = {"data": {"x": 1}, "color": Color.red}
        connection.execute(item.insert().values(row))
        assert connection.execute(select(data)).scalar_one() == {"x": 1}
        assert connection.execute(select(color)).scalar_one() is Color.red


if TYPE_CHECKING:
    Values().color.upper()  # E
    Values().price.upper()  # E
    Integer().with_variant(1, "mysql")  # E
    Integer().with_variant(String)  # E
