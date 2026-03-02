from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class DepartmentPostSchema(BaseModel):
    name: str
    parent_id: Optional[int]
class DepartmentPatchSchema(BaseModel):
    name: Optional[str]
    parent_id: Optional[int]

class EmployerPostSchema(BaseModel):
    full_name: str
    position: str
    hired_date: datetime | None = None



class DepartmentEmployeeSchema(BaseModel):
    name_department: str
    employers: list

class DepartmentChildrenSchema(BaseModel):
    name_department: str
    children: list


class EmployeePatchSchema(BaseModel):
    name: str | None = None
    parent_id: int | None = None


class FullDepartmentGetSchema(BaseModel):
     department: DepartmentPostSchema
     children: list[DepartmentChildrenSchema]
     employees:Optional[list[DepartmentEmployeeSchema]]