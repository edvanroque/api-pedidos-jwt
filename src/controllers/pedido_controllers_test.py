import jwt
import pytest
from werkzeug.security import check_password_hash, generate_password_hash

from src.controllers.pedido_controllers import (
    LoginController,
    PedidoCreatorController,
    PedidoListerController,
    UsuarioCreatorController,
)
from src.error_types.http_conflict import HttpConflict
from src.error_types.http_unauthorized import HttpUnauthorized
from src.error_types.http_unprocessable_entity import HttpUnprocessableEntity
from src.models.sqlite.entities.pedido import Pedido
from src.models.sqlite.entities.usuario import Usuario
from src.security.jwt_handler import ALGORITHM, SECRET_KEY, create_token


def make_usuario(usuario_id=1, username="maria.silva", senha="senha123"):
    return Usuario(
        id=usuario_id, username=username, senha=generate_password_hash(senha)
    )


def make_pedido(pedido_id, descricao, usuario_id):
    return Pedido(id=pedido_id, descricao=descricao, usuario_id=usuario_id)


def test_cadastrar_usuario_guarda_hash_da_senha(mocker):
    repository = mocker.MagicMock()
    repository.get_by_username.return_value = None
    repository.create.return_value = make_usuario()
    controller = UsuarioCreatorController(repository)

    response = controller.create({"username": "maria.silva", "senha": "senha123"})

    dados_salvos = repository.create.call_args[0][0]
    assert dados_salvos["senha"] != "senha123"  # nunca texto puro
    assert check_password_hash(dados_salvos["senha"], "senha123")
    assert response["attributes"] == {"id": 1, "username": "maria.silva"}


def test_cadastrar_usuario_duplicado(mocker):
    repository = mocker.MagicMock()
    repository.get_by_username.return_value = make_usuario()
    controller = UsuarioCreatorController(repository)

    with pytest.raises(HttpConflict):
        controller.create({"username": "maria.silva", "senha": "outra-senha"})
    repository.create.assert_not_called()


def test_cadastrar_usuario_sem_campo_obrigatorio(mocker):
    controller = UsuarioCreatorController(mocker.MagicMock())
    with pytest.raises(HttpUnprocessableEntity):
        controller.create({"username": "maria.silva"})


def test_login_ok_retorna_token_com_id_e_username(mocker):
    repository = mocker.MagicMock()
    repository.get_by_username.return_value = make_usuario()
    controller = LoginController(repository)

    response = controller.login({"username": "maria.silva", "senha": "senha123"})

    attributes = response["attributes"]
    assert attributes["id"] == 1
    assert attributes["username"] == "maria.silva"
    claims = jwt.decode(attributes["token"], SECRET_KEY, algorithms=[ALGORITHM])
    assert claims["id"] == 1
    assert claims["username"] == "maria.silva"
    assert claims["exp"] > claims["iat"]


def test_login_senha_errada(mocker):
    repository = mocker.MagicMock()
    repository.get_by_username.return_value = make_usuario()
    controller = LoginController(repository)

    with pytest.raises(HttpUnauthorized):
        controller.login({"username": "maria.silva", "senha": "senha-errada"})


def test_login_usuario_inexistente_mesma_mensagem(mocker):
    repository = mocker.MagicMock()
    repository.get_by_username.return_value = None
    controller = LoginController(repository)

    with pytest.raises(HttpUnauthorized, match="Credenciais invalidas"):
        controller.login({"username": "ninguem", "senha": "senha123"})


def test_listar_pedidos_sem_token_barrado(mocker):
    controller = PedidoListerController(mocker.MagicMock())
    with pytest.raises(HttpUnauthorized):
        controller.list(None)


def test_listar_pedidos_token_invalido_barrado(mocker):
    controller = PedidoListerController(mocker.MagicMock())
    with pytest.raises(HttpUnauthorized):
        controller.list("Bearer token-invalido")


def test_listar_so_os_proprios_pedidos_isolamento(mocker):
    pedidos_da_maria = [
        make_pedido(1, "Pedido de notebook da Maria", 1),
        make_pedido(2, "Pedido de mouse sem fio da Maria", 1),
    ]
    repository = mocker.MagicMock()
    repository.list_by_usuario.return_value = pedidos_da_maria
    controller = PedidoListerController(repository)

    token = create_token(1, "maria.silva")
    response = controller.list(f"Bearer {token}")

    # A consulta e filtrada pelo id que veio do token da Maria,
    # entao os pedidos do Joao (usuario 2) nunca aparecem aqui.
    repository.list_by_usuario.assert_called_once_with(1)
    assert response["count"] == 2
    assert all(p["usuario_id"] == 1 for p in response["attributes"])


def test_criar_pedido_vinculado_ao_usuario_do_token(mocker):
    repository = mocker.MagicMock()
    repository.create.return_value = make_pedido(3, "Pedido novo do Joao", 2)
    controller = PedidoCreatorController(repository)

    token = create_token(2, "joao.santos")
    response = controller.create(
        f"Bearer {token}", {"descricao": "Pedido novo do Joao", "usuario_id": 1}
    )

    # Mesmo enviando usuario_id de outro no corpo, vale o do token
    repository.create.assert_called_once_with(
        {"descricao": "Pedido novo do Joao", "usuario_id": 2}
    )
    assert response["attributes"]["usuario_id"] == 2


def test_criar_pedido_sem_token_barrado(mocker):
    repository = mocker.MagicMock()
    controller = PedidoCreatorController(repository)

    with pytest.raises(HttpUnauthorized):
        controller.create(None, {"descricao": "Pedido qualquer"})
    repository.create.assert_not_called()


def test_criar_pedido_sem_descricao(mocker):
    controller = PedidoCreatorController(mocker.MagicMock())
    token = create_token(1, "maria.silva")

    with pytest.raises(HttpUnprocessableEntity):
        controller.create(f"Bearer {token}", {})
