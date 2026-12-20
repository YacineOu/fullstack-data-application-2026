import os
from typing import Annotated

from fastapi import Depends, Request

COOKIE_JETON = "access_token"
# Par défaut "true" : un oubli de configuration doit produire un cookie trop protégé, pas l'inverse.
COOKIE_SECURE = os.environ.get("COOKIE_SECURE", "true").lower() == "true"


def get_token(request: Request) -> str | None:
    """Le jeton appartient à la requête du navigateur : on le lit dans son cookie."""
    return request.cookies.get(COOKIE_JETON)


Token = Annotated[str | None, Depends(get_token)]
