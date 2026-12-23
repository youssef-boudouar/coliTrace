from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.core.pagination import Page
from app.modules.livreurs.exceptions import (
    LivreurHasAccountException, LivreurInUseException, LivreurNotFoundException,
)
from app.modules.livreurs.mapper import to_entity, to_read
from app.modules.livreurs.models import Livreur
from app.modules.livreurs.repository import LivreurRepository
from app.modules.livreurs.schemas import LivreurCreate, LivreurRead, LivreurUpdate
from app.modules.livreurs.service import LivreurService
from app.modules.zones.service import ZoneService

class LivreurServiceImpl(LivreurService):
    def __init__(self, db: Session, repo: LivreurRepository, zone_service: ZoneService):
        self.db = db
        self.repo = repo
        self.zone_service = zone_service

    def _get_or_404(self, livreur_id: int) -> Livreur:
        livreur = self.repo.get_by_id(livreur_id)
        if livreur is None:
            raise LivreurNotFoundException(livreur_id)
        return livreur

    def create(self, data: LivreurCreate) -> LivreurRead:
        self.zone_service.get(data.id_zone)   # raises ZoneNotFoundException
        livreur = self.repo.add(to_entity(data))
        self.db.commit()
        self.db.refresh(livreur)
        return to_read(livreur)

    def get(self, livreur_id: int) -> LivreurRead:
        return to_read(self._get_or_404(livreur_id))

    def list_all(
        self, page: int, size: int, q: str | None, id_zone: int | None
    ) -> Page[LivreurRead]:
        livreurs, total = self.repo.find_all(page, size, q, id_zone)
        return Page.create([to_read(l) for l in livreurs], total, page, size)

    def update(self, livreur_id: int, data: LivreurUpdate) -> LivreurRead:
        livreur = self._get_or_404(livreur_id)
        changes = data.model_dump(exclude_unset=True, exclude_none=True)
        new_zone = changes.get("id_zone")
        if new_zone is not None and new_zone != livreur.id_zone:
            self.zone_service.get(new_zone)
        for field, value in changes.items():
            setattr(livreur, field, value)
        self.db.commit()
        self.db.refresh(livreur)
        return to_read(livreur)

    def delete(self, livreur_id: int) -> None:
        livreur = self._get_or_404(livreur_id)
        if livreur.compte is not None:
            raise LivreurHasAccountException(livreur_id)
        try:
            self.repo.delete(livreur)
            self.db.commit()
        except IntegrityError:                # colis still point to it
            self.db.rollback()
            raise LivreurInUseException(livreur_id)
