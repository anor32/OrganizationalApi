import os
import typer
from dotenv import load_dotenv
from sqlalchemy import text, create_engine

from app.settings.db_conn import engine

load_dotenv()
db_name = os.getenv('POSTGRESQL_DATABASE')

system_engine = create_engine(
        f"postgresql://"
        f"{os.getenv('POSTGRESQL_USER')}"
        f":{os.getenv('POSTGRESQL_PASSWORD')}"
        f"@{os.getenv('POSTGRESQL_HOST')}:"
        f"5432/postgres",
    isolation_level="AUTOCOMMIT"  # ← ВАЖНО! Отключаем транзакции
)
def main(operation: str = typer.Option('check', '-op', '--operation', help='выбор операции')):
    if operation == 'create':
        create_db()
    elif operation == 'drop':
        drop_db()
    else:
        check_db()


def create_db():
    """создает базу данных на основе env"""

    if not check_db():
        with system_engine.connect() as conn:
            stmt = text(f'CREATE DATABASE {db_name}')
            conn.execute(stmt)

        print('База данных создана успешно')
    else:
        print("Ошибка создания база существует")

def drop_db():
    """Удаляет базу данных на основе env"""

    if not check_db():
        print("Ошибка удаления базы не существует")
        return
    with system_engine.connect() as conn:
        print(db_name)
        stmt = text(f'DROP DATABASE IF EXISTS "{db_name}"')
        conn.execute(stmt)



    print('База данных Удалена успешно')

def check_db():
    try:
        with system_engine.connect() as conn:
            result = conn.execute(
                text("SELECT 1 FROM pg_database WHERE datname = :db_name"),
                {"db_name": db_name}
            )
            db_exists = result.scalar() is not None
    except Exception as e:
        print('Ошибка базы данных')
        print(e)
        return False

    if db_exists:
        print('база существует')
        return True
    else:
        print('база не существует')
        return False


if __name__ == '__main__':
    typer.run(main)
