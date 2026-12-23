import jwt
from fastapi import Depends, Path
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.exceptions import (
    AuthenticationRequiredException,
    ForbiddenException,
    InvalidTokenException,
)
from app.core.security import decode_access_token
from app.modules.utilisateurs.models import RoleUtilisateur, Utilisateur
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


def get_gestionnaire(
    utilisateur: Utilisateur = Depends(get_utilisateur_connecte),
) -> Utilisateur:
    if utilisateur.role != RoleUtilisateur.GESTIONNAIRE:
        raise ForbiddenException("Accès réservé aux gestionnaires")
    return utilisateur


def get_gestionnaire_ou_client(
    utilisateur: Utilisateur = Depends(get_utilisateur_connecte),
) -> Utilisateur:
    if utilisateur.role not in (RoleUtilisateur.GESTIONNAIRE, RoleUtilisateur.CLIENT):
        raise ForbiddenException("Accès réservé aux gestionnaires et aux clients")
    return utilisateur


def get_livreur_proprietaire(
    livreur_id: int = Path(...),
    utilisateur: Utilisateur = Depends(get_utilisateur_connecte),
) -> Utilisateur:
    if (
        utilisateur.role != RoleUtilisateur.LIVREUR
        or utilisateur.id_livreur != livreur_id
    ):
        raise ForbiddenException("Accès refusé à cette ressource livreur")
    return utilisateur


def get_client_proprietaire(
    client_id: int = Path(...),
    utilisateur: Utilisateur = Depends(get_utilisateur_connecte),
) -> Utilisateur:
    if (
        utilisateur.role != RoleUtilisateur.CLIENT
        or utilisateur.id_client_expediteur != client_id
    ):
        raise ForbiddenException("Accès refusé à cette ressource client")
    return utilisateur
