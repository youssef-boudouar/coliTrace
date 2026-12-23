from fastapi import APIRouter, Depends, Query
from app.core.pagination import Page
from app.modules.auth.dependencies import get_gestionnaire
from app.modules.utilisateurs.dependencies import get_utilisateur_service
from app.modules.utilisateurs.models import RoleUtilisateur, Utilisateur
from app.modules.utilisateurs.schemas import UtilisateurCreate, UtilisateurResponse
from app.modules.utilisateurs.service import UtilisateurService

router = APIRouter(
    prefix="/utilisateurs",
    tags=["utilisateurs"],
    dependencies=[Depends(get_gestionnaire)],
)

@router.post("", response_model=UtilisateurResponse, status_code=201)
def create_utilisateur(
    data: UtilisateurCreate, service: UtilisateurService = Depends(get_utilisateur_service)
):
    return service.create(data)

@router.get("", response_model=Page[UtilisateurResponse])
def list_utilisateurs(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    role: RoleUtilisateur | None = None,
    service: UtilisateurService = Depends(get_utilisateur_service),
):
    return service.list_all(page, size, role)

@router.get("/{utilisateur_id}", response_model=UtilisateurResponse)
def get_utilisateur(
    utilisateur_id: int, service: UtilisateurService = Depends(get_utilisateur_service)
):
    return service.get(utilisateur_id)

@router.delete("/{utilisateur_id}", status_code=204)
def delete_utilisateur(
    utilisateur_id: int,
    acteur: Utilisateur = Depends(get_gestionnaire),
    service: UtilisateurService = Depends(get_utilisateur_service),
):
    service.delete(utilisateur_id, acteur.id)
