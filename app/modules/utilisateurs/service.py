from abc import ABC, abstractmethod

from app.modules.utilisateurs.schemas import TokenResponse


class UtilisateurService(ABC):
    @abstractmethod
    def login(self, email: str, mot_de_passe: str) -> TokenResponse: ...

