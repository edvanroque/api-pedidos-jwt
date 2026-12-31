from sqlalchemy import Column, Integer, String

from src.models.sqlite.settings.base import Base


class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String, nullable=False, unique=True)
    # Guarda o HASH da senha (werkzeug), nunca a senha em texto puro
    senha = Column(String, nullable=False)

    def to_dict(self) -> dict:
        # A senha (nem o hash) nunca sai na resposta da API
        return {"id": self.id, "username": self.username}

    def __repr__(self):
        return f"Usuario(id={self.id}, username={self.username})"
