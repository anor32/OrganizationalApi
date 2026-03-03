from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, ConfigDict


class DepartmentPostSchema(BaseModel):
    name: str
    parent_id: Optional[int]
    model_config = ConfigDict(from_attributes=True)

class DepartmentSchema(DepartmentPostSchema):
    id: int

class DepartmentPatchSchema(BaseModel):
    name: Optional[str] = None
    parent_id: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)

class EmployerPostSchema(BaseModel):
    full_name: str
    position: str
    hired_at: datetime | None = None
    model_config = ConfigDict(from_attributes=True)


class EmployerSchema(EmployerPostSchema):
    id: int

class DepartmentEmployeeSchema(BaseModel):
    name_department: str
    employers: list

    model_config = ConfigDict(from_attributes=True)

class DepartmentChildrenSchema(BaseModel):
    name_department: str
    children: List['DepartmentChildrenSchema']

    model_config = ConfigDict(from_attributes=True)

class EmployeePatchSchema(BaseModel):
    name: str | None = None
    parent_id: int | None = None

    model_config = ConfigDict(from_attributes=True)

class FullDepartmentGetSchema(BaseModel):
     department: DepartmentPostSchema
     children: list[DepartmentChildrenSchema]
     employees:Optional[list[DepartmentEmployeeSchema]]

     model_config = ConfigDict(from_attributes=True)