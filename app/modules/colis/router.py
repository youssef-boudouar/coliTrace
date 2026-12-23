from datetime import datetime
from fastapi import APIRouter, Depends, File, Query, UploadFile
from app.modules.auth.dependencies import get_gestionnaire
from app.core.pagination import Page
from app.modules.colis.dependencies import get_colis_service
from app.modules.colis.models import Priorite, Statut
from app.modules.colis.schemas import (
    ColisCreate, ColisDetail, ColisFilters, ColisRead, HistoriqueRead, LivreurAssign, PrioriteChange,
    SortField, SortOrder, StatutChange,
)
from app.modules.colis.service import ColisService
from app.modules.colis.storage import MAX_PREUVE_SIZE

router = APIRouter(prefix="/colis", tags=["colis"], dependencies=[Depends(get_gestionnaire)])

@router.post("", response_model=ColisDetail, status_code=201)
def create_colis(data: ColisCreate, service: ColisService = Depends(get_colis_service)):
    return service.create(data)

@router.get("", response_model=Page[ColisRead])
def list_colis(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    statut: Statut | None = None,
    priorite: Priorite | None = None,
    id_zone: int | None = None,
    id_livreur: int | None = None,
    id_client_expediteur: int | None = None,
    date_creation_min: datetime | None = None,
    date_creation_max: datetime | None = None,
    sort_by: SortField = SortField.DATE_CREATION,
    order: SortOrder = SortOrder.DESC,
    service: ColisService = Depends(get_colis_service),
):
    filters = ColisFilters(
        statut, priorite, id_zone, id_livreur, id_client_expediteur,
        date_creation_min, date_creation_max,
    )
    return service.list_all(page, size, filters, sort_by, order)

@router.get("/{colis_id}", response_model=ColisDetail)
def get_colis(colis_id: int, service: ColisService = Depends(get_colis_service)):
    return service.get(colis_id)

@router.patch("/{colis_id}/statut", response_model=ColisDetail)
def change_statut(
    colis_id: int, data: StatutChange, service: ColisService = Depends(get_colis_service)
):
    return service.change_statut(colis_id, data)

@router.put("/{colis_id}/livreur", response_model=ColisDetail)
def assign_livreur(
    colis_id: int, data: LivreurAssign, service: ColisService = Depends(get_colis_service)
):
    return service.assign_livreur(colis_id, data)

@router.delete("/{colis_id}/livreur", response_model=ColisDetail)
def unassign_livreur(colis_id: int, service: ColisService = Depends(get_colis_service)):
    return service.unassign_livreur(colis_id)

@router.post("/{colis_id}/preuve", response_model=ColisDetail)
def upload_preuve(
    colis_id: int,
    file: UploadFile = File(...),
    service: ColisService = Depends(get_colis_service),
):
    # read one byte more than the limit so the service can tell the file is too big
    return service.upload_preuve(colis_id, file.file.read(MAX_PREUVE_SIZE + 1))

@router.put("/{colis_id}", response_model=ColisDetail)
def update_colis(
    colis_id: int, data: ColisCreate, service: ColisService = Depends(get_colis_service)
):
    return service.update(colis_id, data)

@router.delete("/{colis_id}", status_code=204)
def delete_colis(colis_id: int, service: ColisService = Depends(get_colis_service)):
    service.delete(colis_id)

@router.patch("/{colis_id}/priorite", response_model=ColisDetail)
def change_priorite(
    colis_id: int, data: PrioriteChange, service: ColisService = Depends(get_colis_service)
):
    return service.change_priorite(colis_id, data)

@router.get("/{colis_id}/historique", response_model=list[HistoriqueRead])
def get_historique(colis_id: int, service: ColisService = Depends(get_colis_service)):
    return service.get(colis_id).historiques     # 404 if the colis does not exist
