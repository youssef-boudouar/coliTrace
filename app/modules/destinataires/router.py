from fastapi import APIRouter, Depends, Query
from app.modules.auth.dependencies import get_gestionnaire, get_gestionnaire_ou_client
from app.core.pagination import Page
from app.modules.destinataires.dependencies import get_destinataire_service
from app.modules.destinataires.schemas import DestinataireCreate, DestinataireRead, DestinataireUpdate
from app.modules.destinataires.service import DestinataireService

router = APIRouter(prefix="/destinataires", tags=["destinataires"])

@router.post("", response_model=DestinataireRead, status_code=201, dependencies=[Depends(get_gestionnaire_ou_client)])
def create_destinataire(data: DestinataireCreate, service: DestinataireService = Depends(get_destinataire_service)):
    return service.create(data)

@router.get("", response_model=Page[DestinataireRead], dependencies=[Depends(get_gestionnaire)])
def list_destinataires(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    q: str | None = None,
    service: DestinataireService = Depends(get_destinataire_service),
):
    return service.list_all(page, size, q)

@router.get("/{destinataire_id}", response_model=DestinataireRead, dependencies=[Depends(get_gestionnaire)])
def get_destinataire(destinataire_id: int, service: DestinataireService = Depends(get_destinataire_service)):
    return service.get(destinataire_id)

@router.patch("/{destinataire_id}", response_model=DestinataireRead, dependencies=[Depends(get_gestionnaire)])
def update_destinataire(destinataire_id: int, data: DestinataireUpdate, service: DestinataireService = Depends(get_destinataire_service)):
    return service.update(destinataire_id, data)

@router.delete("/{destinataire_id}", status_code=204, dependencies=[Depends(get_gestionnaire)])
def delete_destinataire(destinataire_id: int, service: DestinataireService = Depends(get_destinataire_service)):
    service.delete(destinataire_id)
