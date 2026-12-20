from abc import ABC, abstractmethod
from app.modules.suivi.schemas import SuiviRead

class SuiviService(ABC):
    @abstractmethod
    def get(self, numero_suivi: str) -> SuiviRead: ...
