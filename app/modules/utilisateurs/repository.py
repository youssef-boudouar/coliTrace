from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.utilisateurs.models import RoleUtilisateur, Utilisateur


class UtilisateurRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, utilisateur_id: int) -> Utilisateur | None:
        return self.db.get(Utilisateur, utilisateur_id)

    def get_by_email(self, email: str) -> Utilisateur | None:
        email = email.lower()
        stmt = select(Utilisateur).where(Utilisateur.email == email)
        return self.db.scalar(stmt)

    def get_by_livreur_id(self, livreur_id: int) -> Utilisateur | None:
        return self.db.scalar(select(Utilisateur).where(Utilisateur.id_livreur == livreur_id))

    def get_by_client_id(self, client_id: int) -> Utilisateur | None:
        return self.db.scalar(
            select(Utilisateur).where(Utilisateur.id_client_expediteur == client_id)
        )

    def find_all(
        self, page: int, size: int, role: RoleUtilisateur | None
    ) -> tuple[list[Utilisateur], int]:
        stmt = select(Utilisateur)
        if role is not None:
            stmt = stmt.where(Utilisateur.role == role)
        total = self.db.scalar(select(func.count()).select_from(stmt.subquery()))
        rows = self.db.scalars(
            stmt.order_by(Utilisateur.id).offset((page - 1) * size).limit(size)
        ).all()
        return list(rows), total

    def add(self, utilisateur: Utilisateur) -> Utilisateur:
        self.db.add(utilisateur)
        self.db.flush()
        return utilisateur

    def delete(self, utilisateur: Utilisateur) -> None:
        self.db.delete(utilisateur)
        self.db.flush()
