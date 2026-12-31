from src.models.sqlite.entities.pedido import Pedido
from src.models.sqlite.settings.connection import DBConnectionHandler


class PedidoRepository:
    """Acesso a dados da tabela pedidos, sempre filtrado por usuario."""

    def create(self, data: dict):
        with DBConnectionHandler() as db:
            pedido = Pedido(**data)
            db.session.add(pedido)
            db.session.commit()
            db.session.refresh(pedido)
            db.session.expunge(pedido)
            return pedido

    def list_by_usuario(self, usuario_id: int) -> list:
        # Isolamento: a consulta filtra pelo usuario_id do token,
        # entao um usuario nunca enxerga pedidos de outro.
        with DBConnectionHandler() as db:
            pedidos = (
                db.session.query(Pedido)
                .filter(Pedido.usuario_id == usuario_id)
                .order_by(Pedido.id)
                .all()
            )
            for pedido in pedidos:
                db.session.expunge(pedido)
            return pedidos
