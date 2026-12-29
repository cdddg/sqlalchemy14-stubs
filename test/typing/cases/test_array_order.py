"""An ARRAY of a class does not change the type of what comes after it.

pyright remembers that a class is not compatible with a protocol, and uses this
for the instances as well.  The other cases can hide that, so every type here is
only used once.
"""

from typing import List
from typing import Optional
from typing import TYPE_CHECKING

from sqlalchemy import ARRAY as GenericARRAY
from sqlalchemy import Column
from sqlalchemy import func
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Session
from typing_extensions import assert_type


class First(String):
    pass


class Second(String):
    pass


class Third(String):
    pass


class Fourth(String):
    pass


class Values:
    first_items = Column(ARRAY(First), nullable=False)
    first = Column("first", First)
    first_required = Column(First, nullable=False)
    second_items = Column(GenericARRAY(Second), nullable=False)
    second = Column("second", Second)
    second_required = Column(Second(5), nullable=False)


def test_instance_after_class() -> None:
    assert_type(ARRAY(Third), "ARRAY[str]")
    assert_type(ARRAY(Third(5), dimensions=1), "ARRAY[str]")
    assert_type(ARRAY(Third(5), as_tuple=False), "ARRAY[str]")
    assert_type(ARRAY(Third, dimensions=1), "ARRAY[str]")
    assert_type(GenericARRAY(Fourth), "GenericARRAY[str]")
    assert_type(GenericARRAY(Fourth(5), dimensions=1), "GenericARRAY[str]")
    assert_type(GenericARRAY(Fourth(5), False), "GenericARRAY[str]")
    assert_type(GenericARRAY(Fourth, dimensions=1), "GenericARRAY[str]")
    assert isinstance(ARRAY(Third).item_type, Third)


if TYPE_CHECKING:
    assert_type(Values().first_items, List[str])
    assert_type(Values().first, Optional[str])
    assert_type(Values().first_required, str)
    assert_type(Values().second_items, List[str])
    assert_type(Values().second, Optional[str])
    assert_type(Values().second_required, str)
    session = Session()
    longest = session.execute(select(func.max(Values.first))).scalar_one()
    assert_type(longest, Optional[str])
    Values().first.upper()  # E
