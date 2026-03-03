from datetime import datetime

from app.schemas import DepartmentPostSchema, EmployerPostSchema, DepartmentPatchSchema


def test_1_create_department(controller, dept_data):
    data = DepartmentPostSchema(**dept_data)
    result = controller.create_department(data)
    assert result.name == "IT отдел"


def test_2_create_employer_in_dep(controller, root_dept_data, emp_data):
        dept = controller.create_department(DepartmentPostSchema(**root_dept_data))
        emp = EmployerPostSchema(**emp_data)
        result = controller.create_employer_in_dep(dept.id, emp)

        assert result.id is not None
        assert result.full_name == "Иван Иванов"
        assert result.position == "Разработчик"


def test_3_get_department(controller, root_dept_data):
    dept = controller.create_department(DepartmentPostSchema(**root_dept_data))
    result = controller.get_department(dept.id)
    assert result.department.name == "Корневой"


def test_4_get_department_with_child(controller, root_dept_data):
    """Тест 4: get_department с дочерним"""
    root = controller.create_department(DepartmentPostSchema(**root_dept_data))
    child_data = DepartmentPostSchema(name="Дочерний", parent_id=root.id)
    controller.create_department(child_data)

    result = controller.get_department(root.id, depth=2)
    assert len(result.children) == 1
    assert result.children[0].name_department == "Дочерний"

def test_5_get_department_with_employees(controller, root_dept_data, emp_data):
    """Тест 5: get_department с сотрудниками"""
    dept = controller.create_department(DepartmentPostSchema(**root_dept_data))
    emp = EmployerPostSchema(**emp_data)
    controller.create_employer_in_dep(dept.id, emp)

    result = controller.get_department(dept.id, include_employees=True)
    assert len(result.employees) == 1
    assert result.employees[0].name_department == "Корневой"
    assert len(result.employees[0].employers) == 1
    assert result.employees[0].employers[0].full_name == "Иван Иванов"


def test_6_update_department(controller, root_dept_data, update_data):
    """Тест 6: update_department"""
    dept = controller.create_department(DepartmentPostSchema(**root_dept_data))
    data = DepartmentPatchSchema(**update_data)
    result = controller.update_department(dept.id, data)
    assert result.name == "Обновленный"


def test_7_update_department_parent(controller, root_dept_data, another_root_data):
    """Тест 7: update_department смена родителя"""
    parent1 = controller.create_department(DepartmentPostSchema(**root_dept_data))
    parent2 = controller.create_department(DepartmentPostSchema(**another_root_data))
    child = controller.create_department(DepartmentPostSchema(name="Child", parent_id=parent1.id))

    print(f"\n=== TEST 7 DEBUG ===")
    print(f"parent1.id: {parent1.id}")
    print(f"parent2.id: {parent2.id}")
    print(f"child.id: {child.id}")
    print(f"child.parent_id before update: {child.parent_id}")

    data = DepartmentPatchSchema(parent_id=parent2.id)
    print(f"Update data: parent_id={data.parent_id}")

    result = controller.update_department(child.id, data)
    print(f"Result type: {type(result)}")
    print(f"Result: {result}")

    assert result.parent_id == parent2.id


def test_8_delete_department_cascade(controller, root_dept_data, emp_data):
    dept = controller.create_department(DepartmentPostSchema(**root_dept_data))
    emp = EmployerPostSchema(**emp_data)
    emp_result = controller.create_employer_in_dep(dept.id, emp)


    with controller.Session() as session:
        from app.models import Employee
        db_emp = session.get(Employee, emp_result.id)


    result = controller.delete_department(dept.id, mode='cascade')


    assert result == "no content"

def test_9_delete_department_reassign(controller, root_dept_data, another_root_data, emp_data):
    dept = controller.create_department(DepartmentPostSchema(**root_dept_data))
    target = controller.create_department(DepartmentPostSchema(**another_root_data))
    emp = EmployerPostSchema(**emp_data)
    controller.create_employer_in_dep(dept.id, emp)

    result = controller.delete_department(
        dept.id, mode='reassign', reassign_to_department_id=target.id
    )
    assert result == "no content"


def test_10_multiple_employees(controller, root_dept_data):
    dept = controller.create_department(DepartmentPostSchema(**root_dept_data))

    employees = [
        ("Иван Иванов", "Разработчик"),
        ("Петр Петров", "Тестировщик"),
        ("Мария Сидорова", "Аналитик")
    ]

    for name, pos in employees:
        emp_data = {"full_name": name, "position": pos, "hired_at": datetime.now()}
        controller.create_employer_in_dep(dept.id, EmployerPostSchema(**emp_data))

    result = controller.get_department(dept.id, include_employees=True)
    assert len(result.employees[0].employers) == 3


def test_11_deep_nesting(controller):
    """Тест 11: глубокая вложенность"""
    l1 = controller.create_department(DepartmentPostSchema(name="L1", parent_id=None))
    l2 = controller.create_department(DepartmentPostSchema(name="L2", parent_id=l1.id))
    l3 = controller.create_department(DepartmentPostSchema(name="L3", parent_id=l2.id))
    l4 = controller.create_department(DepartmentPostSchema(name="L4", parent_id=l3.id))
    result = controller.get_department(l1.id, depth=4)
    assert len(result.children) == 1
    assert result.children[0].name_department == "L2"
    assert len(result.children[0].children) == 1
    assert result.children[0].children[0].name_department == "L3"
    assert len(result.children[0].children[0].children) == 1
    assert result.children[0].children[0].children[0].name_department == "L4"

def test_12_multiple_children(controller, root_dept_data):
    """Тест 12: несколько дочерних отделов"""
    root = controller.create_department(DepartmentPostSchema(**root_dept_data))

    for i in range(3):
        data = DepartmentPostSchema(name=f"Отдел {i}", parent_id=root.id)
        controller.create_department(data)

    result = controller.get_department(root.id, depth=2)
    assert len(result.children) == 3