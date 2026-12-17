from abc import ABC, abstractmethod
from app.core.pagination import Page
from app.modules.zones.schemas import ZoneCreate, ZoneRead, ZoneUpdate

class ZoneService(ABC):
    @abstractmethod
    def create(self, data: ZoneCreate) -> ZoneRead: ...

    @abstractmethod
    def get(self, zone_id: int) -> ZoneRead: ...

    @abstractmethod
    def list_all(self, page: int, size: int, q: str | None) -> Page[ZoneRead]: ...

    @abstractmethod
    def update(self, zone_id: int, data: ZoneUpdate) -> ZoneRead: ...

    @abstractmethod
    def delete(self, zone_id: int) -> None: ...