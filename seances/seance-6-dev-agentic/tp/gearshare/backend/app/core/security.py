import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone

import jwt  # PyJWT

from app.core.config import settings

# --- Mots de passe : PBKDF2-HMAC-SHA256 (bibliothèque standard) ---------------------------

ALGORITHM = "pbkdf2_sha256"
ITERATIONS = 600_000
SALT_BYTES = 16


def hash_password(password: str) -> str:
    """Condensat auto-descriptif : algorithme$coût$sel$condensat."""
    salt = secrets.token_bytes(SALT_BYTES)  # secrets, jamais random
    dk = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ITERATIONS)
    return f"{ALGORITHM}${ITERATIONS}${salt.hex()}${dk.hex()}"


def verify_password(plain: str, stored: str) -> bool:
    try:
        algorithm, iterations, salt_hex, hash_hex = stored.split("$")
        salt, expected = bytes.fromhex(salt_hex), bytes.fromhex(hash_hex)
        iterations = int(iterations)  # relu dans la chaîne stockée, pas dans ITERATIONS
    except ValueError:
        return False  # condensat malformé (ex. 'x') : connexion refusée, jamais une erreur 500
    if algorithm != ALGORITHM:
        return False
    dk = hashlib.pbkdf2_hmac("sha256", plain.encode(), salt, iterations)
    return hmac.compare_digest(dk, expected)  # comparaison en temps constant


# --- Jeton d'accès : JWT HS256 -----------------------------------------------------------

JWT_ALGORITHM = "HS256"


def create_access_token(user_id: int) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),  # la spécification exige une chaîne
        "iat": now,
        "exp": now + timedelta(minutes=settings.jwt_expire_minutes),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=JWT_ALGORITHM)


def decode_access_token(token: str) -> int:
    """Renvoie l'identifiant de l'utilisateur. Lève jwt.PyJWTError si le jeton est invalide
    (signature, expiration vérifiée par jwt.decode)."""
    payload = jwt.decode(
        token,
        settings.jwt_secret,
        algorithms=[JWT_ALGORITHM],  # liste explicite : jamais confiance au champ "alg" du jeton
        options={"require": ["exp", "iat", "sub"]},
    )
    return int(payload["sub"])
