from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session
from app.modules.clients.models import ClientExpediteur

class ClientRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, client_id: int) -> ClientExpediteur | None:
        return self.db.get(ClientExpediteur, client_id)

    def get_by_email(self, email: str) -> ClientExpediteur | None:
        return self.db.scalar(select(ClientExpediteur).where(ClientExpediteur.email == email))

    def find_all(self, page: int, size: int, q: str | None) -> tuple[list[ClientExpediteur], int]:
        stmt = select(ClientExpediteur)
        if q:
            stmt = stmt.where(or_(
                ClientExpediteur.nom.ilike(f"%{q}%"),
                ClientExpediteur.prenom.ilike(f"%{q}%"),
                ClientExpediteur.email.ilike(f"%{q}%"),
            ))
        total = self.db.scalar(select(func.count()).select_from(stmt.subquery()))
        rows = self.db.scalars(
            stmt.order_by(ClientExpediteur.id).offset((page - 1) * size).limit(size)
        ).all()
        return list(rows), total

    def add(self, client: ClientExpediteur) -> ClientExpediteur:
        self.db.add(client)
        self.db.flush()
        return client

    def delete(self, client: ClientExpediteur) -> None:
        self.db.delete(client)
        self.db.flush()
