from datetime import datetime
from typing import Optional, List

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import DeclarativeBase, Mapped, relationship
from sqlalchemy.testing.schema import mapped_column


class Base(DeclarativeBase):
    pass


class Department(Base):
    __tablename__ = 'departments' # noqa

    id : Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    parent_id:Mapped[Optional[int]] = mapped_column(ForeignKey('departments.id'), ondelete='CASCADE')
    created_at: datetime = mapped_column(default=None,nullable=True)
    employers: Mapped[List['Employee']] = relationship('Employee', back_populates='department',lazy='selectin'  )

class Employee(Base):
    __tablename__ = "employees" # noqa

    id: Mapped[int] = mapped_column(primary_key=True)
    department_id: Mapped[int] = mapped_column(ForeignKey('departments.id'),ondelete='CASCADE')
    department: Mapped['Department'] = relationship(back_populates='employers',uselist=False)
    full_name: Mapped[str]
    position: Mapped[str]
    hired_at: datetime = mapped_column(default=None,nullable=True)
    created_at: datetime = mapped_column(default=datetime.now())


