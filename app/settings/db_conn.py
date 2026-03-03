import urllib

from sqlalchemy import create_engine

from sqlalchemy.orm import declarative_base

from dotenv import load_dotenv
import os

from sqlalchemy.orm import sessionmaker

load_dotenv()
def get_db_url():
    SQL_DB_URL = (f"postgresql+asyncpg://{os.getenv('POSTGRESQL_USER')}"
                   f":{os.getenv('POSTGRESQL_PASSWORD')}"
                   f"@{os.getenv('POSTGRESQL_HOST')}:"
                  f"{os.getenv('POSTGRESQL_PORT')}"
                   f"/{os.getenv('POSTGRESQL_DATABASE')}")
    return SQL_DB_URL
engine = create_engine(get_db_url())
session = sessionmaker(bind=engine)
Base = declarative_base()
