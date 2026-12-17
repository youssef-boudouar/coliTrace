from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session
from app.modules.livreurs.models import Livreur

class LivreurRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, livreur_id: int) -> Livreur | None:
        return self.db.get(Livreur, livreur_id)

    def find_all(
        self, page: int, size: int, q: str | None, id_zone: int | None
    ) -> tuple[list[Livreur], int]:
        stmt = select(Livreur)
        if q:
            stmt = stmt.where(or_(
                Livreur.nom.ilike(f"%{q}%"),
                Livreur.prenom.ilike(f"%{q}%"),
                Livreur.vehicule.ilike(f"%{q}%"),
            ))
        if id_zone is not None:
            stmt = stmt.where(Livreur.id_zone == id_zone)
        total = self.db.scalar(select(func.count()).select_from(stmt.subquery()))
        rows = self.db.scalars(
            stmt.order_by(Livreur.id).offset((page - 1) * size).limit(size)
        ).all()
        return list(rows), total

    def add(self, livreur: Livreur) -> Livreur:
        self.db.add(livreur)
        self.db.flush()
        return livreur

    def delete(self, livreur: Livreur) -> None:
        self.db.delete(livreur)
        self.db.flush()
