from abc import ABC, abstractmethod
from app.core.pagination import Page
from app.modules.destinataires.schemas import DestinataireCreate, DestinataireRead, DestinataireUpdate

class DestinataireService(ABC):
    @abstractmethod
    def create(self, data: DestinataireCreate) -> DestinataireRead: ...

    @abstractmethod
    def get(self, destinataire_id: int) -> DestinataireRead: ...

    @abstractmethod
    def list_all(self, page: int, size: int, q: str | None) -> Page[DestinataireRead]: ...

    @abstractmethod
    def update(self, destinataire_id: int, data: DestinataireUpdate) -> DestinataireRead: ...

    @abstractmethod
    def delete(self, destinataire_id: int) -> None: ...
