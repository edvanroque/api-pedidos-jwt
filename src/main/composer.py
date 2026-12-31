from src.controllers.pedido_controllers import (
    LoginController,
    PedidoCreatorController,
    PedidoListerController,
    UsuarioCreatorController,
)
from src.repositories.pedido_repository import PedidoRepository
from src.repositories.usuario_repository import UsuarioRepository
from src.views.pedido_views import (
    LoginView,
    PedidoCreatorView,
    PedidoListerView,
    UsuarioCreatorView,
)


def usuario_creator_composer():
    return UsuarioCreatorView(UsuarioCreatorController(UsuarioRepository()))


def login_composer():
    return LoginView(LoginController(UsuarioRepository()))


def pedido_lister_composer():
    return PedidoListerView(PedidoListerController(PedidoRepository()))


def pedido_creator_composer():
    return PedidoCreatorView(PedidoCreatorController(PedidoRepository()))
