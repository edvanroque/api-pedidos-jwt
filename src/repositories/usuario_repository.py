from src.models.sqlite.entities.usuario import Usuario
from src.models.sqlite.settings.connection import DBConnectionHandler


class UsuarioRepository:
    """Acesso a dados da tabela usuarios."""

    def create(self, data: dict):
        with DBConnectionHandler() as db:
            usuario = Usuario(**data)
            db.session.add(usuario)
            db.session.commit()
            db.session.refresh(usuario)
            db.session.expunge(usuario)
            return usuario

    def get_by_username(self, username: str):
        with DBConnectionHandler() as db:
            usuario = (
                db.session.query(Usuario)
                .filter(Usuario.username == username)
                .first()
            )
            if usuario is not None:
                db.session.expunge(usuario)
            return usuario
