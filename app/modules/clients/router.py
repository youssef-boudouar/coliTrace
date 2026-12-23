from fastapi import APIRouter, Depends, Query
from app.modules.auth.dependencies import get_gestionnaire
from app.core.pagination import Page
from app.modules.clients.dependencies import get_client_service
from app.modules.clients.schemas import ClientCreate, ClientRead, ClientUpdate
from app.modules.clients.service import ClientService

router = APIRouter(prefix="/clients", tags=["clients"], dependencies=[Depends(get_gestionnaire)])

@router.post("", response_model=ClientRead, status_code=201)
def create_client(data: ClientCreate, service: ClientService = Depends(get_client_service)):
    return service.create(data)

@router.get("", response_model=Page[ClientRead])
def list_clients(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    q: str | None = None,
    service: ClientService = Depends(get_client_service),
):
    return service.list_all(page, size, q)

@router.get("/{client_id}", response_model=ClientRead)
def get_client(client_id: int, service: ClientService = Depends(get_client_service)):
    return service.get(client_id)

@router.patch("/{client_id}", response_model=ClientRead)
def update_client(client_id: int, data: ClientUpdate, service: ClientService = Depends(get_client_service)):
    return service.update(client_id, data)

@router.delete("/{client_id}", status_code=204)
def delete_client(client_id: int, service: ClientService = Depends(get_client_service)):
    service.delete(client_id)
