import logging

from sqlalchemy.orm import Session

from app.core.exceptions import InvalidCredentialsException
from app.core.pagination import Page
from app.core.security import create_access_token, hash_password, verify_password
from app.modules.clients.service import ClientService
from app.modules.colis.service import ColisService
from app.modules.livreurs.service import LivreurService
from app.modules.utilisateurs.exceptions import (
    EmailAlreadyExistsException, FicheAlreadyLinkedException,
    LivreurHasPendingColisException, SelfDeletionException, UtilisateurNotFoundException,
)
from app.modules.utilisateurs.mapper import to_entity, to_read
from app.modules.utilisateurs.models import RoleUtilisateur, Utilisateur
from app.modules.utilisateurs.repository import UtilisateurRepository
from app.modules.utilisateurs.schemas import TokenResponse, UtilisateurCreate, UtilisateurResponse
from app.modules.utilisateurs.service import UtilisateurService

logger = logging.getLogger(__name__)


class UtilisateurServiceImpl(UtilisateurService):
    def __init__(
        self,
        db: Session,
        repo: UtilisateurRepository,
        livreur_service: LivreurService,
        client_service: ClientService,
        colis_service: ColisService,
    ):
        self.db = db
        self.repo = repo
        self.livreur_service = livreur_service
        self.client_service = client_service
        self.colis_service = colis_service

    def _get_or_404(self, utilisateur_id: int) -> Utilisateur:
        utilisateur = self.repo.get_by_id(utilisateur_id)
        if utilisateur is None:
            raise UtilisateurNotFoundException(utilisateur_id)
        return utilisateur

    def login(self, email: str, mot_de_passe: str) -> TokenResponse:
        acc = self.repo.get_by_email(email)
        if acc is None or not verify_password(mot_de_passe, acc.mot_de_passe_hash):
            raise InvalidCredentialsException()
        token = create_access_token(acc.id, acc.role.value)
        return TokenResponse(access_token=token)

    def create(self, data: UtilisateurCreate) -> UtilisateurResponse:
        if self.repo.get_by_email(data.email):
            raise EmailAlreadyExistsException(data.email)
        if data.role == RoleUtilisateur.LIVREUR:
            self.livreur_service.get(data.id_livreur)          # raises LivreurNotFoundException
            if self.repo.get_by_livreur_id(data.id_livreur):
                raise FicheAlreadyLinkedException("livreur", data.id_livreur)
        elif data.role == RoleUtilisateur.CLIENT:
            self.client_service.get(data.id_client_expediteur)  # raises ClientNotFoundException
            if self.repo.get_by_client_id(data.id_client_expediteur):
                raise FicheAlreadyLinkedException("client", data.id_client_expediteur)
        utilisateur = self.repo.add(to_entity(data, hash_password(data.mot_de_passe)))
        self.db.commit()
        self.db.refresh(utilisateur)
        logger.info("Compte %s créé (%s)", utilisateur.id, utilisateur.role.value)
        return to_read(utilisateur)

    def get(self, utilisateur_id: int) -> UtilisateurResponse:
        return to_read(self._get_or_404(utilisateur_id))

    def list_all(
        self, page: int, size: int, role: RoleUtilisateur | None
    ) -> Page[UtilisateurResponse]:
        utilisateurs, total = self.repo.find_all(page, size, role)
        return Page.create([to_read(u) for u in utilisateurs], total, page, size)

    def delete(self, utilisateur_id: int, acteur_id: int) -> None:
        utilisateur = self._get_or_404(utilisateur_id)
        if utilisateur.id == acteur_id:
            raise SelfDeletionException()
        if utilisateur.role == RoleUtilisateur.LIVREUR:
            en_cours = self.colis_service.count_non_livres_by_livreur(utilisateur.id_livreur)
            if en_cours:
                raise LivreurHasPendingColisException(utilisateur.id_livreur, en_cours)
        self.repo.delete(utilisateur)                          # the fiche is never deleted
        self.db.commit()
        logger.info("Compte %s supprimé", utilisateur_id)
