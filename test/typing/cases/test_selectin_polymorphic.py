"""selectin_polymorphic() as a function and as a method of Load."""

from typing import List
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import ForeignKey
from sqlalchemy import Integer
from sqlalchemy import select
from sqlalchemy import String
from sqlalchemy.orm import Load
from sqlalchemy.orm import registry
from sqlalchemy.orm import relationship
from sqlalchemy.orm import selectin_polymorphic
from sqlalchemy.orm import selectinload
from sqlalchemy.orm import Session

reg: registry = registry()


@reg.mapped
class Employee:
    __tablename__ = "employee"
    id = Column(Integer, primary_key=True)
    type = Column(String)
    __mapper_args__ = {"polymorphic_on": type, "polymorphic_identity": "e"}


@reg.mapped
class Company:
    __tablename__ = "company"
    id = Column(Integer, primary_key=True)
    employees = relationship("Manager")  # E[mypy-plugin]


@reg.mapped
class Manager(Employee):
    __tablename__ = "manager"
    manager_id = Column(Integer, ForeignKey("employee.id"), primary_key=True)
    company_id = Column(Integer, ForeignKey("company.id"))
    __mapper_args__ = {"polymorphic_identity": "m"}


def test_function() -> None:
    engine = create_engine("sqlite://")
    reg.metadata.create_all(engine)
    with Session(engine) as session:
        session.add(Manager())
        session.commit()
        stmt = select(Employee).options(
            selectin_polymorphic(Employee, [Manager])
        )
        employees = session.execute(stmt).scalars().all()
        assert "manager_id" in employees[0].__dict__
        without = session.execute(select(Employee)).scalars().all()
        assert len(without) == 1


def test_other_arguments() -> None:
    selectin_polymorphic(Employee, (Manager,))
    selectin_polymorphic(base_cls=Employee, classes=[Manager])
    classes: List[type] = [Manager]
    selectin_polymorphic(Employee, classes)


def test_method() -> None:
    option = selectinload(Company.employees).selectin_polymorphic([Manager])
    assert isinstance(option, Load)
    assert "company" in str(select(Company).options(option))


if TYPE_CHECKING:
    selectin_polymorphic([Manager])  # E
    selectin_polymorphic(Employee, 5)  # E
    selectin_polymorphic()  # E
    selectin_polymorphic(Employee, [Manager], 5)  # E
    Load(Employee).selectin_polymorphic(Employee, [Manager])  # E
    Load(Employee).selectin_polymorphic(5)  # E
    Load(Employee).selectin_polymorphic()  # E
