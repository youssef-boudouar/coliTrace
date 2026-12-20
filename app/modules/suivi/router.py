from fastapi import APIRouter, Depends
from app.modules.suivi.dependencies import get_suivi_service
from app.modules.suivi.schemas import SuiviRead
from app.modules.suivi.service import SuiviService

router = APIRouter(prefix="/suivi", tags=["suivi"])

@router.get("/{numero_suivi}", response_model=SuiviRead)
def get_suivi(numero_suivi: str, service: SuiviService = Depends(get_suivi_service)):
    return service.get(numero_suivi)
