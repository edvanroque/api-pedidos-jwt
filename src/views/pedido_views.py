from src.error_types.http_unprocessable_entity import HttpUnprocessableEntity


class UsuarioCreatorView:
    def __init__(self, controller):
        self.__controller = controller

    def handle(self, body: dict):
        if not isinstance(body, dict):
            raise HttpUnprocessableEntity("Corpo da requisicao deve ser um JSON.")
        response = self.__controller.create(body)
        return response, 201


class LoginView:
    def __init__(self, controller):
        self.__controller = controller

    def handle(self, body: dict):
        if not isinstance(body, dict):
            raise HttpUnprocessableEntity("Corpo da requisicao deve ser um JSON.")
        response = self.__controller.login(body)
        return response, 200


class PedidoListerView:
    def __init__(self, controller):
        self.__controller = controller

    def handle(self, authorization_header):
        response = self.__controller.list(authorization_header)
        return response, 200


class PedidoCreatorView:
    def __init__(self, controller):
        self.__controller = controller

    def handle(self, authorization_header, body: dict):
        response = self.__controller.create(authorization_header, body)
        return response, 201
