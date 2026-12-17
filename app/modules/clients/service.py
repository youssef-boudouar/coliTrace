from abc import ABC, abstractmethod
from app.core.pagination import Page
from app.modules.clients.schemas import ClientCreate, ClientRead, ClientUpdate

class ClientService(ABC):
    @abstractmethod
    def create(self, data: ClientCreate) -> ClientRead: ...

    @abstractmethod
    def get(self, client_id: int) -> ClientRead: ...

    @abstractmethod
    def list_all(self, page: int, size: int, q: str | None) -> Page[ClientRead]: ...

    @abstractmethod
    def update(self, client_id: int, data: ClientUpdate) -> ClientRead: ...

    @abstractmethod
    def delete(self, client_id: int) -> None: ...
