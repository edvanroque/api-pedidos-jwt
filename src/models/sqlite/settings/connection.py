from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# storage.db fica na raiz do projeto, ao lado do run.py
PROJECT_ROOT = Path(__file__).resolve().parents[4]
DATABASE_PATH = PROJECT_ROOT / "storage.db"


class DBConnectionHandler:
    def __init__(self, database_path=None):
        path = Path(database_path) if database_path else DATABASE_PATH
        self.__connection_string = f"sqlite:///{path}"
        self.__engine = None
        self.session = None

    def __enter__(self):
        self.__engine = create_engine(self.__connection_string)
        session_maker = sessionmaker(bind=self.__engine)
        self.session = session_maker()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            self.session.close()
        if self.__engine:
            self.__engine.dispose()
