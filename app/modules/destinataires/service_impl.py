from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.core.pagination import Page
from app.modules.destinataires.exceptions import DestinataireInUseException, DestinataireNotFoundException
from app.modules.destinataires.mapper import to_entity, to_read
from app.modules.destinataires.models import Destinataire
from app.modules.destinataires.repository import DestinataireRepository
from app.modules.destinataires.schemas import DestinataireCreate, DestinataireRead, DestinataireUpdate
from app.modules.destinataires.service import DestinataireService

class DestinataireServiceImpl(DestinataireService):
    def __init__(self, db: Session, repo: DestinataireRepository):
        self.db = db
        self.repo = repo

    def _get_or_404(self, destinataire_id: int) -> Destinataire:
        destinataire = self.repo.get_by_id(destinataire_id)
        if destinataire is None:
            raise DestinataireNotFoundException(destinataire_id)
        return destinataire

    def create(self, data: DestinataireCreate) -> DestinataireRead:
        destinataire = self.repo.add(to_entity(data))
        self.db.commit()
        self.db.refresh(destinataire)
        return to_read(destinataire)

    def get(self, destinataire_id: int) -> DestinataireRead:
        return to_read(self._get_or_404(destinataire_id))

    def list_all(self, page: int, size: int, q: str | None) -> Page[DestinataireRead]:
        destinataires, total = self.repo.find_all(page, size, q)
        return Page.create([to_read(d) for d in destinataires], total, page, size)

    def update(self, destinataire_id: int, data: DestinataireUpdate) -> DestinataireRead:
        destinataire = self._get_or_404(destinataire_id)
        changes = data.model_dump(exclude_unset=True, exclude_none=True)
        for field, value in changes.items():
            setattr(destinataire, field, value)
        self.db.commit()
        self.db.refresh(destinataire)
        return to_read(destinataire)

    def delete(self, destinataire_id: int) -> None:
        destinataire = self._get_or_404(destinataire_id)
        try:
            self.repo.delete(destinataire)
            self.db.commit()
        except IntegrityError:                # colis still point to it
            self.db.rollback()
            raise DestinataireInUseException(destinataire_id)
