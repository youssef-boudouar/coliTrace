from datetime import datetime
from fastapi import APIRouter, Depends, Query
from app.core.pagination import Page
from app.modules.auth.dependencies import get_client_proprietaire
from app.modules.colis.dependencies import get_colis_service
from app.modules.colis.models import Priorite, Statut
from app.modules.colis.schemas import (
    ColisCreate, ColisCreateClient, ColisDetail, ColisFilters, ColisRead, SortField, SortOrder,
)
from app.modules.colis.service import ColisService

router = APIRouter(
    prefix="/clients/{client_id}/colis",
    tags=["colis (client)"],
    dependencies=[Depends(get_client_proprietaire)],
)


@router.post("", response_model=ColisDetail, status_code=201)
def create_colis_client(
    client_id: int,
    data: ColisCreateClient,
    service: ColisService = Depends(get_colis_service),
):
    # the sender is always the client of the path, never a value from the body
    return service.create(ColisCreate(**data.model_dump(), id_client_expediteur=client_id))


@router.get("", response_model=Page[ColisRead])
def list_colis_client(
    client_id: int,
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    statut: Statut | None = None,
    priorite: Priorite | None = None,
    date_creation_min: datetime | None = None,
    date_creation_max: datetime | None = None,
    sort_by: SortField = SortField.DATE_CREATION,
    order: SortOrder = SortOrder.DESC,
    service: ColisService = Depends(get_colis_service),
):
    filters = ColisFilters(
        statut=statut, priorite=priorite, id_client_expediteur=client_id,
        date_creation_min=date_creation_min, date_creation_max=date_creation_max,
    )
    return service.list_all(page, size, filters, sort_by, order)
