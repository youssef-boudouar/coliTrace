"""Fill the database of DATABASE_URL with demo data: python -m app.scripts.seed_demo

Safe to run twice. Zones are found by code_postal, clients, destinataires and accounts by
email. Livreurs and colis have no unique business field, so they are found by their demo
account or name and phone, and by client and description.
"""
import os
import sys
from decimal import Decimal

from sqlalchemy.orm import Session

from app.core.database import SessionLocal, engine
from app.modules.clients.repository import ClientRepository
from app.modules.clients.schemas import ClientCreate
from app.modules.clients.service_impl import ClientServiceImpl
from app.modules.colis.models import Statut
from app.modules.colis.repository import ColisRepository
from app.modules.colis.schemas import (
    ColisCreate, ColisDetail, ColisFilters, LivreurAssign, SortField, SortOrder, StatutChange,
)
from app.modules.colis.service_impl import ColisServiceImpl
from app.modules.destinataires.repository import DestinataireRepository
from app.modules.destinataires.schemas import DestinataireCreate
from app.modules.destinataires.service_impl import DestinataireServiceImpl
from app.modules.livreurs.repository import LivreurRepository
from app.modules.livreurs.schemas import LivreurCreate
from app.modules.livreurs.service_impl import LivreurServiceImpl
from app.modules.utilisateurs.models import RoleUtilisateur
from app.modules.utilisateurs.repository import UtilisateurRepository
from app.modules.utilisateurs.schemas import UtilisateurCreate
from app.modules.utilisateurs.service_impl import UtilisateurServiceImpl
from app.modules.zones.repository import ZoneRepository
from app.modules.zones.schemas import ZoneCreate
from app.modules.zones.service_impl import ZoneServiceImpl
from app.scripts.creer_gestionnaire import validate_password

# the order the state machine imposes
PARCOURS = [Statut.CREE, Statut.COLLECTE, Statut.EN_STOCK, Statut.EN_TRANSIT, Statut.LIVRE]
# placeholder proof of delivery: the service only accepts JPEG, PNG or PDF content
PREUVE_DEMO = b"%PDF-1.4\n% demo proof of delivery\n%%EOF\n"


class Seeder:
    def __init__(self, db: Session, mot_de_passe: str):
        self.mot_de_passe = mot_de_passe
        self.zone_repo = ZoneRepository(db)
        self.client_repo = ClientRepository(db)
        self.destinataire_repo = DestinataireRepository(db)
        self.compte_repo = UtilisateurRepository(db)
        self.zones = ZoneServiceImpl(db, self.zone_repo)
        self.clients = ClientServiceImpl(db, self.client_repo)
        self.destinataires = DestinataireServiceImpl(db, self.destinataire_repo)
        self.livreurs = LivreurServiceImpl(db, LivreurRepository(db), self.zones)
        self.colis = ColisServiceImpl(
            db, ColisRepository(db), self.clients, self.destinataires, self.zones, self.livreurs
        )
        self.comptes = UtilisateurServiceImpl(
            db, self.compte_repo, self.livreurs, self.clients, self.colis
        )

    def zone(self, nom: str, code_postal: str) -> int:
        existante = self.zone_repo.get_by_code_postal(code_postal)
        if existante:
            return existante.id
        return self.zones.create(ZoneCreate(nom=nom, code_postal=code_postal)).id

    def livreur(self, email_compte: str, data: LivreurCreate) -> int:
        compte = self.compte_repo.get_by_email(email_compte)
        if compte and compte.id_livreur:
            return compte.id_livreur
        for livreur in self.livreurs.list_all(1, 100, data.nom, data.id_zone).items:
            if (livreur.nom, livreur.prenom, livreur.telephone) == (
                data.nom, data.prenom, data.telephone
            ):
                return livreur.id
        return self.livreurs.create(data).id

    def client(self, data: ClientCreate) -> int:
        existant = self.client_repo.get_by_email(data.email)
        return existant.id if existant else self.clients.create(data).id

    def destinataire(self, data: DestinataireCreate) -> int:
        trouves, _ = self.destinataire_repo.find_all(1, 100, data.email)
        for destinataire in trouves:
            if destinataire.email == data.email:
                return destinataire.id
        return self.destinataires.create(data).id

    def compte(self, email: str, role: RoleUtilisateur, **fiche: int) -> None:
        if self.compte_repo.get_by_email(email) is None:
            self.comptes.create(UtilisateurCreate(
                email=email, mot_de_passe=self.mot_de_passe, role=role, **fiche,
            ))

    def un_colis(
        self, data: ColisCreate, cible: Statut, id_livreur: int | None = None
    ) -> ColisDetail:
        """Create the colis if needed, then move it forward up to the target status."""
        filtres = ColisFilters(id_client_expediteur=data.id_client_expediteur)
        existants = self.colis.list_all(1, 100, filtres, SortField.DATE_CREATION, SortOrder.ASC)
        id_colis = next(
            (c.id for c in existants.items if c.description == data.description), None
        )
        colis = self.colis.get(id_colis) if id_colis else self.colis.create(data)

        # also finishes a colis left half-way by an interrupted run
        if id_livreur and colis.id_livreur is None and colis.statut in PARCOURS[:3]:
            colis = self.colis.assign_livreur(colis.id, LivreurAssign(id_livreur=id_livreur))
        for statut in PARCOURS[PARCOURS.index(colis.statut) + 1 : PARCOURS.index(cible) + 1]:
            if statut == Statut.LIVRE and not colis.chemin_preuve_livraison:
                colis = self.colis.upload_preuve(colis.id, PREUVE_DEMO)
            colis = self.colis.change_statut(colis.id, StatutChange(statut=statut))
        return colis


def seed(db: Session, mot_de_passe: str) -> tuple[list[ColisDetail], list[int], list[int]]:
    seeder = Seeder(db, mot_de_passe)

    zone_1 = seeder.zone("Casablanca Centre", "20000")
    zone_2 = seeder.zone("Rabat Agdal", "10090")

    livreur_1 = seeder.livreur("demo.livreur1@smartlogi.ma", LivreurCreate(
        nom="Alaoui", prenom="Karim", telephone="0600000001",
        vehicule="Camionnette", id_zone=zone_1,
    ))
    livreur_2 = seeder.livreur("demo.livreur2@smartlogi.ma", LivreurCreate(
        nom="Bennani", prenom="Salma", telephone="0600000002",
        vehicule="Moto", id_zone=zone_2,
    ))
    client_1 = seeder.client(ClientCreate(
        nom="Tazi", prenom="Nadia", email="demo.client1@smartlogi.ma",
        telephone="0600000011", adresse="12 rue des Orangers, Casablanca",
    ))
    client_2 = seeder.client(ClientCreate(
        nom="Idrissi", prenom="Omar", email="demo.client2@smartlogi.ma",
        telephone="0600000012", adresse="4 avenue de France, Rabat",
    ))
    destinataire_1 = seeder.destinataire(DestinataireCreate(
        nom="Fassi", prenom="Hind", email="demo.destinataire1@smartlogi.ma",
        telephone="0600000021", adresse="8 boulevard Zerktouni, Casablanca",
    ))
    destinataire_2 = seeder.destinataire(DestinataireCreate(
        nom="Chraibi", prenom="Yassine", email="demo.destinataire2@smartlogi.ma",
        telephone="0600000022", adresse="21 rue Oukaimeden, Rabat",
    ))

    def demande(description: str, id_zone: int, id_destinataire: int, ville: str) -> ColisCreate:
        return ColisCreate(
            description=description, poids=Decimal("2.50"), ville_destination=ville,
            id_client_expediteur=client_1, id_destinataire=id_destinataire, id_zone=id_zone,
        )

    colis = [
        seeder.un_colis(
            demande("Démo : documents", zone_1, destinataire_1, "Casablanca"), Statut.CREE
        ),
        seeder.un_colis(
            demande("Démo : matériel informatique", zone_1, destinataire_1, "Casablanca"),
            Statut.EN_TRANSIT, livreur_1,
        ),
        seeder.un_colis(
            demande("Démo : vêtements", zone_2, destinataire_2, "Rabat"),
            Statut.LIVRE, livreur_2,
        ),
    ]

    seeder.compte("demo.livreur1@smartlogi.ma", RoleUtilisateur.LIVREUR, id_livreur=livreur_1)
    seeder.compte("demo.livreur2@smartlogi.ma", RoleUtilisateur.LIVREUR, id_livreur=livreur_2)
    seeder.compte(
        "demo.client1@smartlogi.ma", RoleUtilisateur.CLIENT, id_client_expediteur=client_1
    )

    return colis, [livreur_1, livreur_2], [client_1, client_2]


def main() -> int:
    if (engine.url.database or "").endswith("_test"):
        print("Erreur : DATABASE_URL désigne la base de test.", file=sys.stderr)
        return 1
    mot_de_passe = os.environ.get("DEMO_PASSWORD")
    if not mot_de_passe:
        print("Erreur : la variable d'environnement DEMO_PASSWORD est requise.", file=sys.stderr)
        return 1
    # checked here because a pydantic error would echo the password
    try:
        validate_password(mot_de_passe)
    except ValueError as e:
        print(f"Erreur : DEMO_PASSWORD invalide. {e}", file=sys.stderr)
        return 1

    with SessionLocal() as db:
        colis, livreurs, clients = seed(db, mot_de_passe)
    for c in colis:
        print(f"{c.numero_suivi} {c.statut.value}")
    print("Livreurs : " + ", ".join(map(str, livreurs)))
    print("Clients : " + ", ".join(map(str, clients)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
