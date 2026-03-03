from sqlalchemy import select, update
from app.schemas import DepartmentPostSchema, EmployerPostSchema, \
    DepartmentEmployeeSchema, DepartmentChildrenSchema, FullDepartmentGetSchema, DepartmentPatchSchema, \
    DepartmentSchema, EmployerSchema
from app.settings.db_conn import engine
from sqlalchemy.orm import sessionmaker
from app.models import Department, Employee
from collections import deque



class Controller:
    def __init__(self):
        self.Session = sessionmaker(bind=engine)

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

    def create_department(self, data: DepartmentPostSchema) -> DepartmentSchema | str:
        with self.Session() as session:
            dto_model = data.model_dump()
            department = Department(**dto_model)
            session.add(department)
            session.flush()
            if dto_model['parent_id']:
                error =  self.__valid_parent_id(dto_model,department.id,session)
                if error:
                    return error


            session.commit()
            department_dict = DepartmentSchema.model_validate(department)
        return department_dict

    def create_employer_in_dep(self, id, data: EmployerPostSchema) -> EmployerSchema | str:
        with self.Session() as session:
            department = self.__search_department(session, id)
            if not department:
                return 'not found'
            employer_data = data.model_dump()
            employer_data['department_id'] = department.id
            employer = Employee(**employer_data)
            session.add(employer)

            session.commit()
            employer_dict = EmployerSchema.model_validate(employer)
            return employer_dict

    def get_department(self, id, depth=1, include_employees=True) -> FullDepartmentGetSchema | str:
        employees = []
        max_depth = 5
        children = []
        nodes = {}
        if depth > max_depth:
            return 'Error Depth'
        with self.Session() as session:
            department_main = self.__search_department(session, id)
            root_node = DepartmentChildrenSchema(
                name_department=department_main.name,
                children=[]
            )
            nodes[id] = root_node
            if not department_main:
                return 'not found'
            queue = deque([(department_main, 1)])
            while queue:
                dep, current_depth = queue.popleft()
                if include_employees:
                    employees.append(DepartmentEmployeeSchema(
                    name_department=dep.name,
                    employers=dep.employers))
                if current_depth < depth:
                    departments = list(session.scalars(select(Department).where(Department.parent_id == dep.id)))
                    for department in departments:
                        queue.append((department, current_depth + 1))
                        if department.id not in nodes:
                            child_node = DepartmentChildrenSchema(
                                name_department=department.name,
                                children=[]
                            )
                            nodes[department.id] = child_node
                            nodes[dep.id].children.append(child_node)

        resp = FullDepartmentGetSchema(department=department_main,
                                        employees=employees,
                                        children=nodes[id].children)
        return resp



    def update_department(self, department_id, data:DepartmentPatchSchema) -> DepartmentPostSchema | str:
        dto_model = data.model_dump(exclude_unset=True)
        with self.Session() as session:
            department = self.__search_department(session, department_id)

            if not department:
                return 'not found'
            if dto_model.get('parent_id'):
                error = self.__valid_parent_id(dto_model, department.id, session)
                if error:
                    return error
                dep = self.__search_department(session, dto_model['parent_id'])
                if not dep:
                    return 'not found'
            for key, value in dto_model.items():
                setattr(department, key, value)
            session.commit()
            depart_dict = DepartmentPostSchema.model_validate(department)
        return depart_dict

    def delete_department(self, department_id,mode: str,reassign_to_department_id= None):
        with self.Session() as session:
            department = self.__search_department(session, department_id)
            if not department:
                return 'not found'
            if mode == 'cascade':
                session.expunge_all()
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

