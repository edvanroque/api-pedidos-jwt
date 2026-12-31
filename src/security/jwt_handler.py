import os
from datetime import datetime, timedelta, timezone

import jwt

from src.error_types.http_unauthorized import HttpUnauthorized

# Chave de DESENVOLVIMENTO. Em producao, defina a variavel de ambiente
# JWT_SECRET_KEY com um segredo forte e nunca versione o valor real.
SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "chave-secreta-de-desenvolvimento")
ALGORITHM = "HS256"
EXPIRATION_HOURS = 1


def create_token(usuario_id: int, username: str) -> str:
    """Cria o JWT (Header.Payload.Signature) assinado com HS256.

    O payload guarda as claims: sub/id do usuario, username e a
    expiracao (exp) de 1 hora. Nunca coloque senha no payload: ele
    e apenas codificado, qualquer pessoa consegue ler.
    """
    agora = datetime.now(timezone.utc)
    payload = {
        "sub": str(usuario_id),
        "id": usuario_id,
        "username": username,
        "iat": agora,
        "exp": agora + timedelta(hours=EXPIRATION_HOURS),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(authorization_header) -> dict:
    """Valida o header 'Authorization: Bearer <token>'.

    Token ausente, malformado, com assinatura invalida ou expirado
    resulta em 401. Retorna as claims do payload quando valido.
    """
    if not authorization_header or not isinstance(authorization_header, str):
        raise HttpUnauthorized("Token de autenticacao nao fornecido.")

    partes = authorization_header.split()
    if len(partes) != 2 or partes[0].lower() != "bearer":
        raise HttpUnauthorized("Formato invalido. Use: Authorization: Bearer <token>.")

    try:
        return jwt.decode(partes[1], SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError as error:
        raise HttpUnauthorized("Token expirado. Faca login novamente.") from error
    except jwt.InvalidTokenError as error:
        raise HttpUnauthorized("Token invalido.") from error
