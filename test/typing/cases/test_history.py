"""get_history() returns a History, which is a tuple of three collections."""

from typing import Any
from typing import List
from typing import Tuple
from typing import Union

import pytest
from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import Table
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import registry
from sqlalchemy.orm import Session
from sqlalchemy.orm.attributes import get_history
from sqlalchemy.orm.attributes import History
from typing_extensions import assert_type

reg: registry = registry()


@reg.mapped
class User:
    __table__ = Table(
        "user",
        reg.metadata,
        Column("id", Integer, primary_key=True),
        Column("name", String),
    )
    id: Mapped[int]
    name: Mapped[str]


def test_history() -> None:
    engine = create_engine("sqlite://")
    reg.metadata.create_all(engine)
    with Session(engine) as session:
        user = User()
        user.name = "old"
        session.add(user)
        session.flush()
        user.name = "new"
        history = get_history(user, "name")
        assert_type(history, History)
        assert_type(history.added, Union[Tuple[Any, ...], List[Any]])
        assert history.added == ["new"]
        assert history.unchanged == ()
        assert history.deleted == ["old"]
        assert history.added[0] == "new"
        assert history.deleted[0] == "old"
        assert history[2][0] == "old"
        assert_type(history.has_changes(), bool)
        assert history.has_changes()
        assert_type(history.empty(), bool)
        assert not history.empty()
        assert_type(history.sum(), List[Any])
        assert history.sum() == ["new", "old"]
        assert history.non_deleted() == ["new"]
        assert history.non_added() == ["old"]
        added, unchanged, deleted = history
        assert (added, unchanged, deleted) == (["new"], (), ["old"])


def test_wrong() -> None:
    history = get_history(User(), "name")
    with pytest.raises(AttributeError):
        history.removed  # E
