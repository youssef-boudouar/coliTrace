from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from app.modules.utilisateurs.dependencies import get_utilisateur_service
from app.modules.utilisateurs.schemas import TokenResponse
from app.modules.utilisateurs.service import UtilisateurService

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/login", response_model=TokenResponse)
def login(
    form: OAuth2PasswordRequestForm = Depends(),
    service: UtilisateurService = Depends(get_utilisateur_service),
):
    return service.login(form.username, form.password)
