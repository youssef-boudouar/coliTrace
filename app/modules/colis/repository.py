from sqlalchemy import case, func, select
from sqlalchemy.orm import Session, selectinload
from app.modules.colis.models import Colis, HistoriqueLivraison, Priorite, Statut
from app.modules.colis.schemas import ColisFilters, SortField, SortOrder

# sort keys are chosen from this fixed mapping, user input never reaches the query.
# priorite and statut follow their business order, not the alphabetical one.
SORT_COLUMNS = {
    SortField.DATE_CREATION: Colis.date_creation,
    SortField.PRIORITE: case(
        {Priorite.BASSE: 0, Priorite.NORMALE: 1, Priorite.HAUTE: 2}, value=Colis.priorite
    ),
    SortField.STATUT: case(
        {Statut.CREE: 0, Statut.COLLECTE: 1, Statut.EN_STOCK: 2,
         Statut.EN_TRANSIT: 3, Statut.LIVRE: 4},
        value=Colis.statut,
    ),
}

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

    def get_by_numero_suivi(self, numero_suivi: str) -> Colis | None:
        return self.db.scalar(
            select(Colis)
            .options(selectinload(Colis.historiques))
            .where(Colis.numero_suivi == numero_suivi)
        )

    def exists_numero_suivi(self, numero_suivi: str) -> bool:
        return self.db.scalar(
            select(Colis.id).where(Colis.numero_suivi == numero_suivi)
        ) is not None

    def count_non_livres_by_livreur(self, livreur_id: int) -> int:
        return self.db.scalar(
            select(func.count()).select_from(Colis).where(
                Colis.id_livreur == livreur_id, Colis.statut != Statut.LIVRE
            )
        )

    def find_all(
        self, page: int, size: int, filters: ColisFilters,
        sort_by: SortField, order: SortOrder,
    ) -> tuple[list[Colis], int]:
        stmt = select(Colis)
        if filters.statut is not None:
            stmt = stmt.where(Colis.statut == filters.statut)
        if filters.priorite is not None:
            stmt = stmt.where(Colis.priorite == filters.priorite)
        if filters.id_zone is not None:
            stmt = stmt.where(Colis.id_zone == filters.id_zone)
        if filters.id_livreur is not None:
            stmt = stmt.where(Colis.id_livreur == filters.id_livreur)
        if filters.id_client_expediteur is not None:
            stmt = stmt.where(Colis.id_client_expediteur == filters.id_client_expediteur)
        if filters.date_creation_min is not None:
            stmt = stmt.where(Colis.date_creation >= filters.date_creation_min)
        if filters.date_creation_max is not None:
            stmt = stmt.where(Colis.date_creation <= filters.date_creation_max)
        total = self.db.scalar(select(func.count()).select_from(stmt.subquery()))
        column = SORT_COLUMNS[sort_by]
        ordering = column.asc() if order == SortOrder.ASC else column.desc()
        rows = self.db.scalars(
            # Colis.id as tie-breaker keeps pages stable
            stmt.order_by(ordering, Colis.id).offset((page - 1) * size).limit(size)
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
