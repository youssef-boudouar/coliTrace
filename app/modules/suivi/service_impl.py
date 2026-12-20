from app.modules.colis.service import ColisService
from app.modules.suivi.mapper import to_suivi
from app.modules.suivi.schemas import SuiviRead
from app.modules.suivi.service import SuiviService

class SuiviServiceImpl(SuiviService):
    def __init__(self, colis_service: ColisService):
        self.colis_service = colis_service

    def get(self, numero_suivi: str) -> SuiviRead:
        # raises NumeroSuiviNotFoundException
        return to_suivi(self.colis_service.get_by_numero_suivi(numero_suivi))
