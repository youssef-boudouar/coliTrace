from abc import ABC, abstractmethod

from app.core.pagination import Page
from app.modules.utilisateurs.models import RoleUtilisateur
from app.modules.utilisateurs.schemas import TokenResponse, UtilisateurCreate, UtilisateurResponse


class UtilisateurService(ABC):
    @abstractmethod
    def login(self, email: str, mot_de_passe: str) -> TokenResponse: ...

    @abstractmethod
    def create(self, data: UtilisateurCreate) -> UtilisateurResponse: ...

    @abstractmethod
    def get(self, utilisateur_id: int) -> UtilisateurResponse: ...

    @abstractmethod
    def list_all(
        self, page: int, size: int, role: RoleUtilisateur | None
    ) -> Page[UtilisateurResponse]: ...

    @abstractmethod
    def delete(self, utilisateur_id: int, acteur_id: int) -> None: ...
