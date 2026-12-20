from fastapi import Depends
from app.modules.colis.dependencies import get_colis_service
from app.modules.colis.service import ColisService
from app.modules.suivi.service import SuiviService
from app.modules.suivi.service_impl import SuiviServiceImpl

def get_suivi_service(colis_service: ColisService = Depends(get_colis_service)) -> SuiviService:
    return SuiviServiceImpl(colis_service)
