import pytest
from datetime import datetime

import sqlalchemy

from app.services import Controller
from app.settings.db_conn import Base
@pytest.fixture(scope='session')
def engine():
    engine = sqlalchemy.create_engine('sqlite:///test.db')
    Base.metadata.create_all(engine)
    return engine
@pytest.fixture(autouse=True)
def cleanup_database(engine):
    """Очищает БД перед каждым тестом"""
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield

@pytest.fixture
def controller():
    """Фикстура контроллера"""
    return Controller()

@pytest.fixture
def dept_data():
    """Данные для создания отдела"""
    return {
        "name": "IT отдел",
        "parent_id": None
    }

@pytest.fixture
def emp_data():
    """Данные для создания сотрудника"""
    return {
        "full_name": "Иван Иванов",
        "position": "Разработчик",
        "hired_at": datetime.now()
    }

@pytest.fixture
def root_dept_data():
    return {"name": "Корневой", "parent_id": None}

@pytest.fixture
def another_root_data():
    return {"name": "Другой корневой", "parent_id": None}

@pytest.fixture
def update_data():
    return {"name": "Обновленный"}