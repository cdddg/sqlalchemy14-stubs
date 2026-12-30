"""Every method of a Query."""

from typing import Any
from typing import List
from typing import Optional
from typing import Tuple
from typing import TYPE_CHECKING
from typing import Union

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import ForeignKey
from sqlalchemy import insert
from sqlalchemy import Integer
from sqlalchemy import LABEL_STYLE_TABLENAME_PLUS_COL
from sqlalchemy import String
from sqlalchemy import Table
from sqlalchemy import text
from sqlalchemy.orm import FromStatement
from sqlalchemy.orm import joinedload
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import Query
from sqlalchemy.orm import registry
from sqlalchemy.orm import relationship
from sqlalchemy.orm import RelationshipProperty
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from sqlalchemy.sql import Alias
from sqlalchemy.sql import ColumnElement
from sqlalchemy.sql import Select
from sqlalchemy.sql import Subquery
from sqlalchemy.sql.base import ImmutableColumnCollection
from sqlalchemy.sql.elements import Label
from sqlalchemy.sql.selectable import CTE
from sqlalchemy.sql.selectable import Exists
from sqlalchemy.sql.selectable import ScalarSelect
from sqlalchemy.util import immutabledict
from typing_extensions import assert_type

reg: registry = registry()


@reg.mapped
class User:
    __table__ = Table(
        "user",
        reg.metadata,
        Column("id", Integer, primary_key=True),
        Column("name", String(10)),
        Column("parent_id", ForeignKey("user.id")),
    )
    id: Mapped[int]
    name: Mapped[Optional[str]]
    parent_id: Mapped[Optional[int]]
    children: "RelationshipProperty[List[User]]" = relationship("User")


def new_session() -> Session:
    engine = create_engine("sqlite://", poolclass=StaticPool)
    reg.metadata.create_all(engine)
    session = Session(engine)
    session.execute(
        insert(User), [{"name": "a"}, {"name": "b"}, {"name": "c"}]
    )
    return session


def test_criteria() -> None:
    session = new_session()
    query: "Query[User]" = session.query(User)
    assert_type(query.where(User.id == 1), "Query[User]")
    assert_type(query.filter(User.id == 1, User.name == "a"), "Query[User]")
    assert_type(query.order_by(User.id.desc()), "Query[User]")
    assert_type(query.group_by(User.id), "Query[User]")
    assert_type(query.group_by(User.id).having(User.id > 1), "Query[User]")
    assert_type(query.distinct(), "Query[User]")
    assert_type(query.limit(1), "Query[User]")
    assert_type(query.offset(1), "Query[User]")
    assert_type(query.slice(0, 1), "Query[User]")
    assert_type(query.join(User.children), "Query[User]")
    assert_type(query.join(User, User.id == 1, isouter=True), "Query[User]")
    assert_type(query.outerjoin(User.children), "Query[User]")
    assert_type(query.reset_joinpoint(), "Query[User]")
    assert_type(query.select_from(User), "Query[User]")
    assert_type(query.correlate(User), "Query[User]")
    assert_type(query.with_for_update(nowait=True), "Query[User]")
    assert_type(query.params(a=1), "Query[User]")
    assert query.where(User.id == 1).one().name == "a"
    assert len(query.order_by(User.id).limit(2).all()) == 2
    assert len(query.order_by(User.id).offset(1).all()) == 2
    assert [user.id for user in query.slice(0, 1)] == [1]
    assert query.filter(text("id = :a")).params(a=2).one().name == "b"


def test_sets() -> None:
    session = new_session()
    query: "Query[User]" = session.query(User)
    first = query.where(User.id == 1)
    assert_type(first.union(query), "Query[User]")
    assert_type(first.union_all(query), "Query[User]")
    assert_type(first.intersect(query), "Query[User]")
    assert_type(first.intersect_all(query), "Query[User]")
    assert_type(first.except_(query), "Query[User]")
    assert_type(first.except_all(query), "Query[User]")
    assert first.union_all(query).count() == 4
    assert first.intersect(query).one().id == 1
    assert first.except_(query).all() == []


def test_options() -> None:
    session = new_session()
    query: "Query[User]" = session.query(User)
    assert_type(query.options(joinedload(User.children)), "Query[User]")
    assert_type(query.execution_options(a=1), "Query[User]")
    options = query.get_execution_options()
    assert_type(options, "immutabledict[str, Any]")
    assert_type(query.yield_per(1), "Query[User]")
    assert_type(query.populate_existing(), "Query[User]")
    assert_type(query.autoflush(False), "Query[User]")
    assert_type(query.enable_eagerloads(False), "Query[User]")
    assert_type(query.enable_assertions(False), "Query[User]")
    assert_type(
        query.set_label_style(LABEL_STYLE_TABLENAME_PLUS_COL), "Query[User]"
    )
    assert_type(query.with_labels(), "Query[User]")
    assert_type(query.with_session(session), "Query[User]")
    assert_type(
        query.with_transformation(lambda query: query.limit(1)), "Query[User]"
    )
    assert_type(query.only_return_tuples(True), "Query[User]")
    assert_type(query.is_single_entity, bool)
    assert len(query.with_transformation(lambda q: q.limit(1)).all()) == 1
    assert query.get_execution_options() == {}


def test_values() -> None:
    session = new_session()
    query: "Query[User]" = session.query(User)
    assert_type(query.count(), int)
    assert_type(query[0], User)
    assert_type(query[0:1], "List[User]")
    assert_type(query.get(1), "Optional[User]")
    assert_type(query.value(User.id), "Optional[Any]")
    assert_type(
        list(query.values(User.id, User.name)), "List[Tuple[Any, ...]]"
    )
    assert_type(query.column_descriptions, "List[Any]")
    for user in query:
        assert_type(user, User)
    assert query.count() == 3
    assert query.order_by(User.id)[1].name == "b"
    assert list(query.values(User.id)) == [(1,), (2,), (3,)]


def test_update_and_delete() -> None:
    session = new_session()
    query: "Query[User]" = session.query(User)
    assert_type(query.where(User.id == 1).update({"name": "d"}), int)
    assert_type(
        query.where(User.id == 2).update(
            {User.name: "e"}, synchronize_session=False
        ),
        int,
    )
    assert_type(query.where(User.id == 3).delete(), int)
    assert query.where(User.id == 1).one().name == "d"
    assert query.delete(synchronize_session="fetch") == 2


def test_statement() -> None:
    session = new_session()
    query: "Query[User]" = session.query(User)
    subquery = query.subquery("a")
    assert_type(subquery, Subquery)
    assert_type(subquery.c, "ImmutableColumnCollection[ColumnElement[Any]]")
    assert_type(subquery.c.id, "ColumnElement[Any]")
    assert isinstance(subquery, Subquery)
    assert session.query(subquery.c.id).count() == 3
    assert_type(query.cte("a", recursive=True), CTE)
    assert_type(query.label("a"), "Label[Any]")
    assert_type(query.scalar_subquery(), ScalarSelect)
    assert_type(query.as_scalar(), ScalarSelect)
    assert_type(query.exists(), Exists)
    assert_type(query.statement, "Union[Select[Any], FromStatement]")
    assert_type(query.selectable, "Union[Select[Any], FromStatement]")
    assert isinstance(query.cte(), CTE)
    assert isinstance(query.label("a"), Label)
    assert isinstance(query.exists(), Exists)
    assert isinstance(session.query(User.id).scalar_subquery(), ScalarSelect)
    assert session.query(query.where(User.id == 1).exists()).scalar() is True
    stmt = text("SELECT * FROM user WHERE id = 2")
    assert_type(query.from_statement(stmt), "Query[User]")
    assert query.from_statement(stmt).one().name == "b"


def test_whereclause() -> None:
    query: "Query[User]" = Session().query(User)
    assert_type(query.whereclause, "Optional[ColumnElement[Any]]")
    assert query.whereclause is None
    where = query.where(User.id == 1).whereclause
    assert where is not None
    assert str(where.compile()) == '"user".id = :id_1'
    assert query.where(where).whereclause is not None


if TYPE_CHECKING:
    query: "Query[User]" = Session().query(User)
    query.count().id  # E
    query.whereclause.compile()  # E
    alias: Alias = query.subquery()  # E
    query.where(User.id == 1).first().id  # E
    query.limit(1).all().id  # E
