import secrets
from sqlalchemy.orm import Session
from app.core.pagination import Page
from app.modules.clients.service import ClientService
from app.modules.colis.exceptions import (
    ColisNotAssignableException, ColisNotFoundException, LivreurZoneMismatchException,
)
from app.modules.colis.mapper import to_detail, to_entity, to_read
from app.modules.colis.models import Colis, HistoriqueLivraison, Statut
from app.modules.colis.repository import ColisRepository
from app.modules.colis.schemas import ColisCreate, ColisDetail, ColisRead, LivreurAssign, StatutChange
from app.modules.colis.service import ColisService
from app.modules.colis.state_machine import check_transition
from app.modules.destinataires.service import DestinataireService
from app.modules.livreurs.service import LivreurService
from app.modules.zones.service import ZoneService

# a livreur can only be (un)assigned before the colis leaves the stock
ASSIGNABLE_STATUTS = {Statut.CREE, Statut.COLLECTE, Statut.EN_STOCK}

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
        return self._detail(colis.id)

    def get(self, colis_id: int) -> ColisDetail:
        return self._detail(colis_id)

    def list_all(self, page: int, size: int) -> Page[ColisRead]:
        colis, total = self.repo.find_all(page, size)
        return Page.create([to_read(c) for c in colis], total, page, size)

    def change_statut(self, colis_id: int, data: StatutChange) -> ColisDetail:
        colis = self._get_or_404(colis_id)
        check_transition(colis.statut, data.statut)           # raises InvalidStatusTransitionException
        colis.statut = data.statut
        self._add_historique(colis, data.commentaire)
        self.db.commit()                                      # statut + historique together
        return self._detail(colis.id)

    def assign_livreur(self, colis_id: int, data: LivreurAssign) -> ColisDetail:
        colis = self._get_or_404(colis_id)
        livreur = self.livreur_service.get(data.id_livreur)   # raises LivreurNotFoundException
        if livreur.id_zone != colis.id_zone:
            raise LivreurZoneMismatchException(livreur.id, livreur.id_zone, colis.id_zone)
        self._check_assignable(colis)
        colis.id_livreur = livreur.id
        self._add_historique(colis, f"Livreur {livreur.id} affecté")
        self.db.commit()
        return self._detail(colis.id)

    def unassign_livreur(self, colis_id: int) -> ColisDetail:
        colis = self._get_or_404(colis_id)
        self._check_assignable(colis)
        colis.id_livreur = None
        self._add_historique(colis, "Livreur désaffecté")
        self.db.commit()
        return self._detail(colis.id)
