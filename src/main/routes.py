from flask import Blueprint, jsonify, request

from src.error_types.error_handler import handle_errors
from src.main.composer import (
    login_composer,
    pedido_creator_composer,
    pedido_lister_composer,
    usuario_creator_composer,
)

pedido_routes_bp = Blueprint("pedido_routes", __name__)


@pedido_routes_bp.route("/usuarios", methods=["POST"])
def create_usuario():
    try:
        body, status = usuario_creator_composer().handle(request.get_json(silent=True))
        return jsonify(body), status
    except Exception as error:  # noqa: BLE001 - tratado pelo error_handler
        return handle_errors(error)


@pedido_routes_bp.route("/login", methods=["POST"])
def login():
    try:
        body, status = login_composer().handle(request.get_json(silent=True))
        return jsonify(body), status
    except Exception as error:  # noqa: BLE001
        return handle_errors(error)


@pedido_routes_bp.route("/pedidos", methods=["GET"])
def list_pedidos():
    try:
        body, status = pedido_lister_composer().handle(
            request.headers.get("Authorization")
        )
        return jsonify(body), status
    except Exception as error:  # noqa: BLE001
        return handle_errors(error)


@pedido_routes_bp.route("/pedidos", methods=["POST"])
def create_pedido():
    try:
        body, status = pedido_creator_composer().handle(
            request.headers.get("Authorization"), request.get_json(silent=True)
        )
        return jsonify(body), status
    except Exception as error:  # noqa: BLE001
        return handle_errors(error)
