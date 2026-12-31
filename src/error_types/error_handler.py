from flask import jsonify

from src.error_types.http_bad_request import HttpBadRequest
from src.error_types.http_conflict import HttpConflict
from src.error_types.http_unauthorized import HttpUnauthorized
from src.error_types.http_unprocessable_entity import HttpUnprocessableEntity


def handle_errors(error: Exception):
    if isinstance(
        error,
        (HttpBadRequest, HttpUnauthorized, HttpConflict, HttpUnprocessableEntity),
    ):
        return jsonify({"error": error.message}), error.status_code
    return jsonify({"error": "Erro interno do servidor."}), 500
