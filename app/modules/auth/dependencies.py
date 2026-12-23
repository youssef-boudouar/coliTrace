import jwt
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.exceptions import (
    AuthenticationRequiredException,
    InvalidTokenException,
)
from app.core.security import decode_access_token
from app.modules.utilisateurs.models import Utilisateur
from app.modules.utilisateurs.repository import UtilisateurRepository

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login", auto_error=False)


def get_utilisateur_connecte(
    token: str | None = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> Utilisateur:
    if not token:
        raise AuthenticationRequiredException()
    try:
        payload = decode_access_token(token)
        utilisateur_id = int(payload["sub"])
    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise InvalidTokenException()
    # re-read on every request: a deleted account must lose access immediately
    utilisateur = UtilisateurRepository(db).get_by_id(utilisateur_id)
    if utilisateur is None:
        raise InvalidTokenException()
    return utilisateur
