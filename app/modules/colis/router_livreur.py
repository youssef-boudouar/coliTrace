from datetime import datetime
from fastapi import APIRouter, Depends, File, Query, UploadFile
from app.core.pagination import Page
from app.modules.auth.dependencies import get_livreur_proprietaire
from app.modules.colis.dependencies import get_colis_service
from app.modules.colis.exceptions import ColisIntrouvableException, ColisNotFoundException
from app.modules.colis.models import Priorite, Statut
from app.modules.colis.schemas import (
    ColisDetail, ColisFilters, ColisRead, SortField, SortOrder, StatutChange,
)
from app.modules.colis.service import ColisService
from app.modules.colis.storage import MAX_PREUVE_SIZE

router = APIRouter(
    prefix="/livreurs/{livreur_id}/colis",
    tags=["colis (livreur)"],
    dependencies=[Depends(get_livreur_proprietaire)],
)


def _check_colis_du_livreur(service: ColisService, livreur_id: int, colis_id: int) -> None:
    """404 when the colis does not exist OR is not assigned to this livreur."""
    try:
        colis = service.get(colis_id)
    except ColisNotFoundException:
        raise ColisIntrouvableException()
    if colis.id_livreur != livreur_id:
        raise ColisIntrouvableException()


@router.get("", response_model=Page[ColisRead])
def list_colis_livreur(
    livreur_id: int,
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
        statut=statut, priorite=priorite, id_livreur=livreur_id,
        date_creation_min=date_creation_min, date_creation_max=date_creation_max,
    )
    return service.list_all(page, size, filters, sort_by, order)


@router.patch("/{colis_id}/statut", response_model=ColisDetail)
def change_statut_livreur(
    livreur_id: int,
    colis_id: int,
    data: StatutChange,
    service: ColisService = Depends(get_colis_service),
):
    _check_colis_du_livreur(service, livreur_id, colis_id)
    return service.change_statut(colis_id, data)


@router.put("/{colis_id}/preuve", response_model=ColisDetail)
def upload_preuve_livreur(
    livreur_id: int,
    colis_id: int,
    file: UploadFile = File(...),
    service: ColisService = Depends(get_colis_service),
):
    _check_colis_du_livreur(service, livreur_id, colis_id)
    return service.upload_preuve(colis_id, file.file.read(MAX_PREUVE_SIZE + 1))
