from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session
from app.modules.destinataires.models import Destinataire

class DestinataireRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, destinataire_id: int) -> Destinataire | None:
        return self.db.get(Destinataire, destinataire_id)

    def find_all(self, page: int, size: int, q: str | None) -> tuple[list[Destinataire], int]:
        stmt = select(Destinataire)
        if q:
            stmt = stmt.where(or_(
                Destinataire.nom.ilike(f"%{q}%"),
                Destinataire.prenom.ilike(f"%{q}%"),
                Destinataire.email.ilike(f"%{q}%"),
            ))
        total = self.db.scalar(select(func.count()).select_from(stmt.subquery()))
        rows = self.db.scalars(
            stmt.order_by(Destinataire.id).offset((page - 1) * size).limit(size)
        ).all()
        return list(rows), total

    def add(self, destinataire: Destinataire) -> Destinataire:
        self.db.add(destinataire)
        self.db.flush()
        return destinataire

    def delete(self, destinataire: Destinataire) -> None:
        self.db.delete(destinataire)
        self.db.flush()
