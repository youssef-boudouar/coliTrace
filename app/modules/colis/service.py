from abc import ABC, abstractmethod
from app.core.pagination import Page
from app.modules.colis.schemas import ColisCreate, ColisDetail, ColisRead, StatutChange

class ColisService(ABC):
    @abstractmethod
    def create(self, data: ColisCreate) -> ColisDetail: ...

    @abstractmethod
    def get(self, colis_id: int) -> ColisDetail: ...

    @abstractmethod
    def list_all(self, page: int, size: int) -> Page[ColisRead]: ...

    @abstractmethod
    def change_statut(self, colis_id: int, data: StatutChange) -> ColisDetail: ...
