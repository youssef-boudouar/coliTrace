from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.core.pagination import Page
from app.modules.clients.exceptions import (
    ClientEmailAlreadyExistsException, ClientHasAccountException, ClientInUseException,
    ClientNotFoundException,
)
from app.modules.clients.mapper import to_entity, to_read
from app.modules.clients.models import ClientExpediteur
from app.modules.clients.repository import ClientRepository
from app.modules.clients.schemas import ClientCreate, ClientRead, ClientUpdate
from app.modules.clients.service import ClientService

class ClientServiceImpl(ClientService):
    def __init__(self, db: Session, repo: ClientRepository):
        self.db = db
        self.repo = repo

    def _get_or_404(self, client_id: int) -> ClientExpediteur:
        client = self.repo.get_by_id(client_id)
        if client is None:
            raise ClientNotFoundException(client_id)
        return client

    def create(self, data: ClientCreate) -> ClientRead:
        if self.repo.get_by_email(data.email):
            raise ClientEmailAlreadyExistsException(data.email)
        client = self.repo.add(to_entity(data))
        self.db.commit()
        self.db.refresh(client)
        return to_read(client)

    def get(self, client_id: int) -> ClientRead:
        return to_read(self._get_or_404(client_id))

    def list_all(self, page: int, size: int, q: str | None) -> Page[ClientRead]:
        clients, total = self.repo.find_all(page, size, q)
        return Page.create([to_read(c) for c in clients], total, page, size)

    def update(self, client_id: int, data: ClientUpdate) -> ClientRead:
        client = self._get_or_404(client_id)
        changes = data.model_dump(exclude_unset=True, exclude_none=True)
        new_email = changes.get("email")
        if new_email and new_email != client.email and self.repo.get_by_email(new_email):
            raise ClientEmailAlreadyExistsException(new_email)
        for field, value in changes.items():
            setattr(client, field, value)
        self.db.commit()
        self.db.refresh(client)
        return to_read(client)

    def delete(self, client_id: int) -> None:
        client = self._get_or_404(client_id)
        if client.compte is not None:
            raise ClientHasAccountException(client_id)
        try:
            self.repo.delete(client)
            self.db.commit()
        except IntegrityError:                # colis still point to it
            self.db.rollback()
            raise ClientInUseException(client_id)
