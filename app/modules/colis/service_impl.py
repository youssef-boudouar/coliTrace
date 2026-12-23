import logging
import secrets
from sqlalchemy.orm import Session
from app.core.pagination import Page
from app.modules.clients.service import ClientService
from app.modules.colis import storage
from app.modules.colis.exceptions import (
    ColisNotAssignableException, ColisNotDeletableException, ColisNotEditableException,
    ColisNotFoundException, InvalidDateRangeException, InvalidPreuveFileException,
    InvalidStatusTransitionException, LivreurZoneMismatchException,
    NumeroSuiviNotFoundException, PreuveNotAllowedException, PreuveRequiredException,
    PrioriteLockedException,
)
from app.modules.colis.mapper import to_detail, to_entity, to_read
from app.modules.colis.models import Colis, HistoriqueLivraison, Statut
from app.modules.colis.repository import ColisRepository
from app.modules.colis.schemas import (
    ColisCreate, ColisDetail, ColisFilters, ColisRead, LivreurAssign, PrioriteChange,
    SortField, SortOrder, StatutChange,
)
from app.modules.colis.service import ColisService
from app.modules.colis.state_machine import check_transition
from app.modules.destinataires.service import DestinataireService
from app.modules.livreurs.service import LivreurService
from app.modules.zones.service import ZoneService

logger = logging.getLogger(__name__)

# a livreur can only be (un)assigned before the colis leaves the stock
ASSIGNABLE_STATUTS = {Statut.CREE, Statut.COLLECTE, Statut.EN_STOCK}

# the type is detected from the file's first bytes, not from the client's Content-Type
PREUVE_SIGNATURES = {
    b"\xff\xd8\xff": ".jpg",
    b"\x89PNG\r\n\x1a\n": ".png",
    b"%PDF-": ".pdf",
}

def _preuve_extension(content: bytes) -> str:
    for signature, extension in PREUVE_SIGNATURES.items():
        if content.startswith(signature):
            return extension
    raise InvalidPreuveFileException("seuls les formats JPEG, PNG et PDF sont acceptés")

class ColisServiceImpl(ColisService):
    def __init__(
        self,
        db: Session,
        repo: ColisRepository,
        client_service: ClientService,
        destinataire_service: DestinataireService,
        zone_service: ZoneService,
        livreur_service: LivreurService,
    ):
        self.db = db
        self.repo = repo
        self.client_service = client_service
        self.destinataire_service = destinataire_service
        self.zone_service = zone_service
        self.livreur_service = livreur_service

    def _get_or_404(self, colis_id: int) -> Colis:
        colis = self.repo.get_by_id(colis_id)
        if colis is None:
            raise ColisNotFoundException(colis_id)
        return colis

    def _detail(self, colis_id: int) -> ColisDetail:
        colis = self.repo.get_with_historiques(colis_id)
        if colis is None:
            raise ColisNotFoundException(colis_id)
        return to_detail(colis)

    def _add_historique(self, colis: Colis, commentaire: str | None) -> None:
        self.repo.add_historique(
            HistoriqueLivraison(id_colis=colis.id, statut=colis.statut, commentaire=commentaire)
        )

    def _check_assignable(self, colis: Colis) -> None:
        if colis.statut not in ASSIGNABLE_STATUTS:
            raise ColisNotAssignableException(colis.id, colis.statut)

    def _generate_numero_suivi(self) -> str:
        while True:
            numero = "COL-" + secrets.token_hex(5).upper()   # 10 uppercase hex chars
            if not self.repo.exists_numero_suivi(numero):
                return numero

    def create(self, data: ColisCreate) -> ColisDetail:
        self.client_service.get(data.id_client_expediteur)    # raises ClientNotFoundException
        self.destinataire_service.get(data.id_destinataire)   # raises DestinataireNotFoundException
        self.zone_service.get(data.id_zone)                   # raises ZoneNotFoundException
        colis = to_entity(data, self._generate_numero_suivi())
        colis.statut = Statut.CREE
        self.repo.add(colis)
        self._add_historique(colis, "Colis créé")
        self.db.commit()                                      # the ONLY commit
        logger.info("Colis %s créé (%s)", colis.id, colis.numero_suivi)
        return self._detail(colis.id)

    def get(self, colis_id: int) -> ColisDetail:
        return self._detail(colis_id)

    def get_by_numero_suivi(self, numero_suivi: str) -> ColisDetail:
        colis = self.repo.get_by_numero_suivi(numero_suivi)
        if colis is None:
            raise NumeroSuiviNotFoundException(numero_suivi)
        return to_detail(colis)

    def list_all(
        self, page: int, size: int, filters: ColisFilters, sort_by: SortField, order: SortOrder
    ) -> Page[ColisRead]:
        if (filters.date_creation_min and filters.date_creation_max
                and filters.date_creation_min > filters.date_creation_max):
            raise InvalidDateRangeException()
        colis, total = self.repo.find_all(page, size, filters, sort_by, order)
        return Page.create([to_read(c) for c in colis], total, page, size)

    def change_statut(self, colis_id: int, data: StatutChange) -> ColisDetail:
        colis = self._get_or_404(colis_id)
        try:
            check_transition(colis.statut, data.statut)       # raises InvalidStatusTransitionException
        except InvalidStatusTransitionException:
            logger.warning(
                "Colis %s : transition refusée %s -> %s", colis.id, colis.statut.value, data.statut.value
            )
            raise
        if data.statut == Statut.LIVRE and not colis.chemin_preuve_livraison:
            raise PreuveRequiredException(colis.id)
        ancien = colis.statut
        colis.statut = data.statut
        self._add_historique(colis, data.commentaire)
        self.db.commit()                                      # statut + historique together
        logger.info("Colis %s : statut %s -> %s", colis.id, ancien.value, data.statut.value)
        return self._detail(colis.id)

    def assign_livreur(self, colis_id: int, data: LivreurAssign) -> ColisDetail:
        colis = self._get_or_404(colis_id)
        livreur = self.livreur_service.get(data.id_livreur)   # raises LivreurNotFoundException
        if livreur.id_zone != colis.id_zone:
            logger.warning(
                "Colis %s : livreur %s refusé, zone %s au lieu de %s",
                colis.id, livreur.id, livreur.id_zone, colis.id_zone,
            )
            raise LivreurZoneMismatchException(livreur.id, livreur.id_zone, colis.id_zone)
        self._check_assignable(colis)
        colis.id_livreur = livreur.id
        self._add_historique(colis, f"Livreur {livreur.id} affecté")
        self.db.commit()
        logger.info("Colis %s : livreur %s affecté", colis.id, livreur.id)
        return self._detail(colis.id)

    def unassign_livreur(self, colis_id: int) -> ColisDetail:
        colis = self._get_or_404(colis_id)
        self._check_assignable(colis)
        ancien_livreur = colis.id_livreur
        colis.id_livreur = None
        self._add_historique(colis, "Livreur désaffecté")
        self.db.commit()
        logger.info("Colis %s : livreur %s désaffecté", colis.id, ancien_livreur)
        return self._detail(colis.id)

    def upload_preuve(self, colis_id: int, content: bytes) -> ColisDetail:
        colis = self._get_or_404(colis_id)
        if colis.statut != Statut.EN_TRANSIT:
            raise PreuveNotAllowedException(colis.id, colis.statut)
        if len(content) > storage.MAX_PREUVE_SIZE:
            raise InvalidPreuveFileException("taille maximale de 5 Mo dépassée")
        extension = _preuve_extension(content)
        ancien = colis.chemin_preuve_livraison
        colis.chemin_preuve_livraison = storage.save_file(content, extension)
        try:
            self.db.commit()
        except Exception:
            storage.delete_file(colis.chemin_preuve_livraison)
            raise
        if ancien:                                            # a new proof replaces the old file
            storage.delete_file(ancien)
        logger.info("Colis %s : preuve de livraison enregistrée (%s)", colis.id, extension)
        return self._detail(colis.id)

    def update(self, colis_id: int, data: ColisCreate) -> ColisDetail:
        colis = self._get_or_404(colis_id)
        if colis.statut != Statut.CREE:
            raise ColisNotEditableException(colis.id, colis.statut)
        self.client_service.get(data.id_client_expediteur)
        self.destinataire_service.get(data.id_destinataire)
        zone = self.zone_service.get(data.id_zone)
        livreur_retire = None
        if colis.id_livreur is not None and zone.id != colis.id_zone:
            livreur_retire = colis.id_livreur
            colis.id_livreur = None   # the assigned livreur belongs to the old zone
        for field, value in data.model_dump().items():
            setattr(colis, field, value)
        self._add_historique(colis, "Colis modifié")
        self.db.commit()
        if livreur_retire is not None:
            logger.info("Colis %s : livreur %s désaffecté (changement de zone)", colis.id, livreur_retire)
        return self._detail(colis.id)

    def delete(self, colis_id: int) -> None:
        colis = self._get_or_404(colis_id)
        if colis.statut != Statut.CREE:
            raise ColisNotDeletableException(colis.id, colis.statut)
        self.repo.delete(colis)
        self.db.commit()
        logger.info("Colis %s supprimé", colis_id)

    def change_priorite(self, colis_id: int, data: PrioriteChange) -> ColisDetail:
        colis = self._get_or_404(colis_id)
        if colis.statut == Statut.LIVRE:
            raise PrioriteLockedException(colis.id)
        ancienne = colis.priorite
        colis.priorite = data.priorite
        self._add_historique(colis, f"Priorité {ancienne.value} -> {data.priorite.value}")
        self.db.commit()
        return self._detail(colis.id)

    def count_non_livres_by_livreur(self, livreur_id: int) -> int:
        return self.repo.count_non_livres_by_livreur(livreur_id)
