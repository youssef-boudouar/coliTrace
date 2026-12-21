from sqlalchemy  import select
from sqlalchemy.orm import Session

from app.modules.utilisateurs.models import Utilisateur


class UtilisateurRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, utilisateur_id: int) -> Utilisateur | None:
        return self.db.get(Utilisateur, utilisateur_id)

    def get_by_email(self, email: str) -> Utilisateur | None:
        email = email.lower()
        stmt = select(Utilisateur).where(Utilisateur.email == email)
        return self.db.scalar(stmt)

    def add(self, utilisateur: Utilisateur) -> Utilisateur:
        self.db.add(utilisateur)
        self.db.flush()
        return utilisateur

 