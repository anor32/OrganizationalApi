from sqlalchemy import select, update
from app.schemas import  DepartmentPostSchema, EmployerPostSchema, \
    DepartmentEmployeeSchema, DepartmentChildrenSchema, FullDepartmentGetSchema, DepartmentPatchSchema
from app.settings.db_conn import engine
from sqlalchemy.orm import sessionmaker
from app.models import Department, Employee
from collections import deque


class Controller:


    def __valid_parent_id(self, data:dict,current_dept_id:int,session)->str:
            if data['parent_id'] == current_dept_id:
                return 'Bad id'
            departments = list(session.scalars(select(Department).where(Department.parent_id == current_dept_id)))
            for dep in departments:
                if dep.name == data['name']:
                    return 'Bad name'
    def __search_department(self,session,id) -> bool | DepartmentPostSchema:
        department = session.scalar(select(Department).where(Department.id == id))
        if not department:
            return False
        return department

    def create_department(self, data: DepartmentPostSchema) -> DepartmentPostSchema | str:
        with sessionmaker(engine=engine) as session:
            dto_model = data.model_dump()
            department = Department(**dto_model)
            session.add(department)
            session.flush()
            if dto_model['parent_id']:
                error =  self.__valid_parent_id(dto_model,department.id,session)
                if error:
                    return error
            session.commit()
        department_dict = DepartmentPostSchema.model_validate(department)
        return department_dict

    def create_employer_in_dep(self, id, data: EmployerPostSchema) -> EmployerPostSchema | str:
        with sessionmaker(engine=engine) as session:
            department = self.__search_department(session, id)
            if not department:
                return 'not found'
            data['department_id'] = department
            employer = Employee(**data.model_dump())
            session.add(employer)
            employer_dict = EmployerPostSchema.model_validate(employer)
            return employer_dict

    def get_department(self, id, depth=1, include_employees=True) -> FullDepartmentGetSchema | str:
        employees = []
        max_depth = 5
        children = []
        if depth > max_depth:
            return 'Error Depth'
        with sessionmaker(engine=engine) as session:
            department_main = self.__search_department(session, id)
            if not department_main:
                return 'not found'
            queue = deque([(department_main, 1)])
            while queue:
                dep, current_depth = queue.popleft()
                if current_depth >= depth:
                    continue
                departments = list(session.scalars(select(Department).where(Department.parent_id == dep.id)))
                if include_employees:
                    employees.append(DepartmentEmployeeSchema(
                        name_department=dep.name,
                        employers=dep.employers))
                children.append(DepartmentChildrenSchema(name_department = dep.name,children=departments))

                for department in departments:
                    queue.append((department, current_depth + 1))


        resp = FullDepartmentGetSchema(department=department_main,
                                        employees=employees,
                                        children=children)
        return resp



    def update_department(self, department_id, data:DepartmentPatchSchema) -> DepartmentPostSchema | str:
        dto_model = data.model_dump()
        with sessionmaker(engine=engine) as session:
            department = self.__search_department(session, department_id)

            if not department:
                return 'not found'
            if dto_model['parent_id']:
                search_error = self.__search_department(session, dto_model['parent_id'])
                error = self.__valid_parent_id(dto_model, dto_model['parent_id'], session)
                if error and search_error:
                    return "Bad request"
            for key, value in dto_model.items():
                setattr(department, key, value)
            session.commit()
            depart_dict = DepartmentPostSchema.model_validate(department)
        return depart_dict

    def delete_department(self, department_id,mode: str,reassign_to_department_id= None):
        with sessionmaker(engine=engine) as session:
            department = self.__search_department(session, department_id)
            if not department:
                return 'not found'
            if mode == 'cascade':
                session.delete(department)
            elif mode == 'reassign' and reassign_to_department_id:
                reassign_depart = session.scalar(select(Department).where(Department.id == reassign_to_department_id))
                if not reassign_depart:
                    return 'Not Found'
                session.execute(
                    update(Department)
                    .where(Department.parent_id == department_id)
                    .values(parent_id=reassign_depart.id)
                )
                session.execute(
                    update(Employee)
                    .where(Employee.department_id == department_id)
                    .values(department_id=reassign_depart.id)
                )
            else:
                return 'mode not supported'
            session.commit()
            return "no content"

