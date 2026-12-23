from app.core.exceptions import InvalidCredentialsException
from app.core.security import create_access_token, verify_password
from app.modules.utilisateurs.repository import UtilisateurRepository
from app.modules.utilisateurs.schemas import TokenResponse
from app.modules.utilisateurs.service import UtilisateurService


class UtilisateurServiceImpl(UtilisateurService):
    def __init__(self, repo: UtilisateurRepository):
        self.repo = repo

    def login(self, email: str, mot_de_passe: str):
        acc = self.repo.get_by_email(email)
        if acc is None or not verify_password(mot_de_passe, acc.mot_de_passe_hash):
            raise InvalidCredentialsException()
        token = create_access_token(acc.id, acc.role.value)
        return TokenResponse(access_token=token)