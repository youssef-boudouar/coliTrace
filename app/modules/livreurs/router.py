from fastapi import APIRouter, Depends, Query
from app.modules.auth.dependencies import get_gestionnaire
from app.core.pagination import Page
from app.modules.livreurs.dependencies import get_livreur_service
from app.modules.livreurs.schemas import LivreurCreate, LivreurRead, LivreurUpdate
from app.modules.livreurs.service import LivreurService

router = APIRouter(prefix="/livreurs", tags=["livreurs"], dependencies=[Depends(get_gestionnaire)])

@router.post("", response_model=LivreurRead, status_code=201)
def create_livreur(data: LivreurCreate, service: LivreurService = Depends(get_livreur_service)):
    return service.create(data)

@router.get("", response_model=Page[LivreurRead])
def list_livreurs(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    q: str | None = None,
    id_zone: int | None = None,
    service: LivreurService = Depends(get_livreur_service),
):
    return service.list_all(page, size, q, id_zone)

@router.get("/{livreur_id}", response_model=LivreurRead)
def get_livreur(livreur_id: int, service: LivreurService = Depends(get_livreur_service)):
    return service.get(livreur_id)

@router.patch("/{livreur_id}", response_model=LivreurRead)
def update_livreur(livreur_id: int, data: LivreurUpdate, service: LivreurService = Depends(get_livreur_service)):
    return service.update(livreur_id, data)

@router.delete("/{livreur_id}", status_code=204)
def delete_livreur(livreur_id: int, service: LivreurService = Depends(get_livreur_service)):
    service.delete(livreur_id)
