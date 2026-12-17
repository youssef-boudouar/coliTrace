from abc import ABC, abstractmethod
from app.core.pagination import Page
from app.modules.livreurs.schemas import LivreurCreate, LivreurRead, LivreurUpdate

class LivreurService(ABC):
    @abstractmethod
    def create(self, data: LivreurCreate) -> LivreurRead: ...

    @abstractmethod
    def get(self, livreur_id: int) -> LivreurRead: ...

    @abstractmethod
    def list_all(
        self, page: int, size: int, q: str | None, id_zone: int | None
    ) -> Page[LivreurRead]: ...

    @abstractmethod
    def update(self, livreur_id: int, data: LivreurUpdate) -> LivreurRead: ...

    @abstractmethod
    def delete(self, livreur_id: int) -> None: ...
