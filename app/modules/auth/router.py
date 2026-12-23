from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from app.modules.auth.dependencies import get_utilisateur_connecte
from app.modules.utilisateurs.dependencies import get_utilisateur_service
from app.modules.utilisateurs.schemas import TokenResponse, UtilisateurResponse
from app.modules.utilisateurs.mapper import to_read
from app.modules.utilisateurs.models import Utilisateur
from app.modules.utilisateurs.service import UtilisateurService

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/login", response_model=TokenResponse)
def login(
    form: OAuth2PasswordRequestForm = Depends(),
    service: UtilisateurService = Depends(get_utilisateur_service),
):
    return service.login(form.username, form.password)


@router.get("/me", response_model=UtilisateurResponse)
def me(utilisateur: Utilisateur = Depends(get_utilisateur_connecte)):
    return to_read(utilisateur)
