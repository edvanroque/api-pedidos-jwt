from werkzeug.security import check_password_hash, generate_password_hash

from src.error_types.http_bad_request import HttpBadRequest
from src.error_types.http_conflict import HttpConflict
from src.error_types.http_unauthorized import HttpUnauthorized
from src.error_types.http_unprocessable_entity import HttpUnprocessableEntity
from src.security.jwt_handler import create_token, decode_token


def _validar_credenciais(data: dict) -> tuple:
    if not isinstance(data, dict) or not data:
        raise HttpUnprocessableEntity("Corpo da requisicao invalido ou vazio.")

    faltantes = [campo for campo in ("username", "senha") if data.get(campo) is None]
    if faltantes:
        raise HttpUnprocessableEntity(
            f"Campos obrigatorios faltando: {', '.join(faltantes)}."
        )

    username, senha = data["username"], data["senha"]
    if not isinstance(username, str) or not username.strip():
        raise HttpBadRequest("Campo username deve ser um texto nao vazio.")
    if not isinstance(senha, str) or not senha:
        raise HttpBadRequest("Campo senha deve ser um texto nao vazio.")
    return username.strip(), senha


class UsuarioCreatorController:
    """Cadastra um usuario guardando apenas o hash da senha."""

    def __init__(self, repository):
        self.__repository = repository

    def create(self, data: dict) -> dict:
        username, senha = _validar_credenciais(data)

        if self.__repository.get_by_username(username) is not None:
            raise HttpConflict("Username ja cadastrado.")

        usuario = self.__repository.create(
            {"username": username, "senha": generate_password_hash(senha)}
        )
        return {"type": "usuario", "count": 1, "attributes": usuario.to_dict()}


class LoginController:
    """Autentica e devolve o JWT com id e username do usuario."""

    def __init__(self, repository):
        self.__repository = repository

    def login(self, data: dict) -> dict:
        username, senha = _validar_credenciais(data)

        usuario = self.__repository.get_by_username(username)
        # Mesma mensagem para usuario inexistente e senha errada,
        # para nao revelar qual campo errou.
        if usuario is None or not check_password_hash(usuario.senha, senha):
            raise HttpUnauthorized("Credenciais invalidas.")

        token = create_token(usuario.id, usuario.username)
        return {
            "type": "auth",
            "count": 1,
            "attributes": {
                "id": usuario.id,
                "username": usuario.username,
                "token": token,
            },
        }


class PedidoListerController:
    """Lista somente os pedidos do usuario identificado pelo token."""

    def __init__(self, repository):
        self.__repository = repository

    def list(self, authorization_header) -> dict:
        claims = decode_token(authorization_header)
        pedidos = self.__repository.list_by_usuario(claims["id"])
        return {
            "type": "pedidos",
            "count": len(pedidos),
            "attributes": [pedido.to_dict() for pedido in pedidos],
        }


class PedidoCreatorController:
    """Cria um pedido vinculado ao usuario do token, nunca a outro."""

    def __init__(self, repository):
        self.__repository = repository

    def create(self, authorization_header, data: dict) -> dict:
        claims = decode_token(authorization_header)

        if not isinstance(data, dict) or data.get("descricao") is None:
            raise HttpUnprocessableEntity(
                'Informe a descricao do pedido no corpo: {"descricao": texto}.'
            )
        descricao = data["descricao"]
        if not isinstance(descricao, str) or not descricao.strip():
            raise HttpBadRequest("Campo descricao deve ser um texto nao vazio.")

        pedido = self.__repository.create(
            {"descricao": descricao.strip(), "usuario_id": claims["id"]}
        )
        return {"type": "pedido", "count": 1, "attributes": pedido.to_dict()}
