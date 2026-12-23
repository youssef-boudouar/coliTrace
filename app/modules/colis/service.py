from abc import ABC, abstractmethod
from app.core.pagination import Page
from app.modules.colis.schemas import (
    ColisCreate, ColisDetail, ColisFilters, ColisRead, LivreurAssign, PrioriteChange,
    SortField, SortOrder, StatutChange,
)

class ColisService(ABC):
    @abstractmethod
    def create(self, data: ColisCreate) -> ColisDetail: ...

    @abstractmethod
    def get(self, colis_id: int) -> ColisDetail: ...

    @abstractmethod
    def get_by_numero_suivi(self, numero_suivi: str) -> ColisDetail: ...

    @abstractmethod
    def list_all(
        self, page: int, size: int, filters: ColisFilters, sort_by: SortField, order: SortOrder
    ) -> Page[ColisRead]: ...

    @abstractmethod
    def change_statut(self, colis_id: int, data: StatutChange) -> ColisDetail: ...

    @abstractmethod
    def assign_livreur(self, colis_id: int, data: LivreurAssign) -> ColisDetail: ...

    @abstractmethod
    def unassign_livreur(self, colis_id: int) -> ColisDetail: ...

    @abstractmethod
    def upload_preuve(self, colis_id: int, content: bytes) -> ColisDetail: ...

    @abstractmethod
    def update(self, colis_id: int, data: ColisCreate) -> ColisDetail: ...

    @abstractmethod
    def delete(self, colis_id: int) -> None: ...

    @abstractmethod
    def change_priorite(self, colis_id: int, data: PrioriteChange) -> ColisDetail: ...

    @abstractmethod
    def count_non_livres_by_livreur(self, livreur_id: int) -> int: ...
