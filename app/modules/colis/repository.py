from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload
from app.modules.colis.models import Colis, HistoriqueLivraison

class ColisRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, colis_id: int) -> Colis | None:
        return self.db.get(Colis, colis_id)

    def get_with_historiques(self, colis_id: int) -> Colis | None:
        return self.db.scalar(
            select(Colis)
            .options(selectinload(Colis.historiques))
            .where(Colis.id == colis_id)
        )

    def exists_numero_suivi(self, numero_suivi: str) -> bool:
        return self.db.scalar(
            select(Colis.id).where(Colis.numero_suivi == numero_suivi)
        ) is not None

    def find_all(self, page: int, size: int) -> tuple[list[Colis], int]:
        total = self.db.scalar(select(func.count()).select_from(Colis))
        rows = self.db.scalars(
            select(Colis).order_by(Colis.id).offset((page - 1) * size).limit(size)
        ).all()
        return list(rows), total

    def add(self, colis: Colis) -> Colis:
        self.db.add(colis)
        self.db.flush()
        return colis

    def delete(self, colis: Colis) -> None:
        self.db.delete(colis)          # historiques are removed by the cascade
        self.db.flush()

    def add_historique(self, historique: HistoriqueLivraison) -> HistoriqueLivraison:
        self.db.add(historique)
        self.db.flush()
        return historique
