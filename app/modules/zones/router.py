from fastapi import APIRouter, Depends, Query
from app.modules.auth.dependencies import get_gestionnaire, get_gestionnaire_ou_client
from app.core.pagination import Page
from app.modules.zones.dependencies import get_zone_service
from app.modules.zones.schemas import ZoneCreate, ZoneRead, ZoneUpdate
from app.modules.zones.service import ZoneService

router = APIRouter(prefix="/zones", tags=["zones"])

@router.post("", response_model=ZoneRead, status_code=201, dependencies=[Depends(get_gestionnaire)])
def create_zone(data: ZoneCreate, service: ZoneService = Depends(get_zone_service)):
    return service.create(data)

@router.get("", response_model=Page[ZoneRead], dependencies=[Depends(get_gestionnaire_ou_client)])
def list_zones(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    q: str | None = None,
    service: ZoneService = Depends(get_zone_service),
):
    return service.list_all(page, size, q)

@router.get("/{zone_id}", response_model=ZoneRead, dependencies=[Depends(get_gestionnaire_ou_client)])
def get_zone(zone_id: int, service: ZoneService = Depends(get_zone_service)):
    return service.get(zone_id)

@router.patch("/{zone_id}", response_model=ZoneRead, dependencies=[Depends(get_gestionnaire)])
def update_zone(zone_id: int, data: ZoneUpdate, service: ZoneService = Depends(get_zone_service)):
    return service.update(zone_id, data)

@router.delete("/{zone_id}", status_code=204, dependencies=[Depends(get_gestionnaire)])
def delete_zone(zone_id: int, service: ZoneService = Depends(get_zone_service)):
    service.delete(zone_id)