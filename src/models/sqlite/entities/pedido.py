from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String

from src.models.sqlite.settings.base import Base


class Pedido(Base):
    __tablename__ = "pedidos"

    id = Column(Integer, primary_key=True, autoincrement=True)
    descricao = Column(String, nullable=False)
    data_criacao = Column(
        DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)

    def to_dict(self) -> dict:
        data = self.data_criacao
        return {
            "id": self.id,
            "descricao": self.descricao,
            "data_criacao": data.isoformat() if isinstance(data, datetime) else data,
            "usuario_id": self.usuario_id,
        }

    def __repr__(self):
        return f"Pedido(id={self.id}, descricao={self.descricao}, usuario_id={self.usuario_id})"
