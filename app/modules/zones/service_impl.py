from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.core.pagination import Page
from app.modules.zones.exceptions import (
    ZoneCodePostalAlreadyExistsException, ZoneInUseException, ZoneNotFoundException,
)
from app.modules.zones.mapper import to_entity, to_read
from app.modules.zones.models import Zone
from app.modules.zones.repository import ZoneRepository
from app.modules.zones.schemas import ZoneCreate, ZoneRead, ZoneUpdate
from app.modules.zones.service import ZoneService

class ZoneServiceImpl(ZoneService):
    def __init__(self, db: Session, repo: ZoneRepository):
        self.db = db
        self.repo = repo

    def _get_or_404(self, zone_id: int) -> Zone:
        zone = self.repo.get_by_id(zone_id)
        if zone is None:
            raise ZoneNotFoundException(zone_id)
        return zone

    def create(self, data: ZoneCreate) -> ZoneRead:
        if self.repo.get_by_code_postal(data.code_postal):
            raise ZoneCodePostalAlreadyExistsException(data.code_postal)
        zone = self.repo.add(to_entity(data))
        self.db.commit()                      # the ONLY commit
        self.db.refresh(zone)
        return to_read(zone)

    def get(self, zone_id: int) -> ZoneRead:
        return to_read(self._get_or_404(zone_id))

    def list_all(self, page: int, size: int, q: str | None) -> Page[ZoneRead]:
        zones, total = self.repo.find_all(page, size, q)
        return Page.create([to_read(z) for z in zones], total, page, size)

    def update(self, zone_id: int, data: ZoneUpdate) -> ZoneRead:
        zone = self._get_or_404(zone_id)
        changes = data.model_dump(exclude_unset=True, exclude_none=True)
        new_code = changes.get("code_postal")
        if new_code and new_code != zone.code_postal and self.repo.get_by_code_postal(new_code):
            raise ZoneCodePostalAlreadyExistsException(new_code)
        for field, value in changes.items():
            setattr(zone, field, value)
        self.db.commit()
        self.db.refresh(zone)
        return to_read(zone)

    def delete(self, zone_id: int) -> None:
        zone = self._get_or_404(zone_id)
        try:
            self.repo.delete(zone)
            self.db.commit()
        except IntegrityError:                # livreurs or colis still point to it
            self.db.rollback()
            raise ZoneInUseException(zone_id)