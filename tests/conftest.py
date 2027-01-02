import os

# must be set before anything from app is imported: app.core.config reads them at import time.
# Assigned (not setdefault) so the tests can never pick up the dev database.
os.environ["DATABASE_URL"] = "postgresql+psycopg://sdms:sdms@localhost:5433/colitrace_test"
os.environ["JWT_SECRET_KEY"] = "test-only-secret-key-never-used-outside-the-tests"
os.environ["CORS_ORIGINS"] = '["http://localhost:5173"]'
os.environ["GROQ_API_KEY"] = ""   # the tests can never reach Groq
os.environ["CHATBOT_MAX_QUESTIONS"] = "30"
os.environ["CHATBOT_PERIODE_SECONDES"] = "600"
os.environ["DEMO_VISITOR_CLIENT_ID"] = ""

from itertools import count
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.core.database import Base, SessionLocal, engine
from app.core.exceptions import ChatbotIndisponibleException
from app.core.security import hash_password
from app.main import app
from app.modules.chatbot.client_ia import ClientIA, get_client_ia
from app.modules.chatbot.limite import limite_questions
from app.modules.clients.repository import ClientRepository
from app.modules.clients.schemas import ClientCreate
from app.modules.clients.service_impl import ClientServiceImpl
from app.modules.livreurs.repository import LivreurRepository
from app.modules.livreurs.schemas import LivreurCreate
from app.modules.livreurs.service_impl import LivreurServiceImpl
from app.modules.utilisateurs.mapper import to_entity
from app.modules.utilisateurs.repository import UtilisateurRepository
from app.modules.utilisateurs.schemas import UtilisateurCreate
from app.modules.zones.repository import ZoneRepository
from app.modules.zones.schemas import ZoneCreate
from app.modules.zones.service_impl import ZoneServiceImpl

RACINE = Path(__file__).resolve().parent.parent
MOT_DE_PASSE = "motdepasse-de-test"


class FauxClientIA(ClientIA):
    REPONSE = "Réponse factice du chatbot"

    def envoyer(self, messages: list[dict]) -> str:
        return self.REPONSE


class ClientIAEnPanne(ClientIA):
    def envoyer(self, messages: list[dict]) -> str:
        raise ChatbotIndisponibleException()


def _verifier_base_de_test(nom: str | None) -> None:
    if not nom or not nom.endswith("_test"):
        raise RuntimeError(f"Refusing to run on database {nom!r}: its name must end with '_test'")


@pytest.fixture(scope="session")
def base_migree():
    _verifier_base_de_test(engine.url.database)
    command.upgrade(Config(str(RACINE / "alembic.ini")), "head")


@pytest.fixture(autouse=True)
def base_vide(request):
    # unit tests must run without any database
    if request.node.get_closest_marker("unit"):
        return
    request.getfixturevalue("base_migree")
    with engine.begin() as connexion:
        # ask the server itself which database we are on, right before destroying data
        _verifier_base_de_test(connexion.scalar(text("SELECT current_database()")))
        tables = ", ".join(f'"{table.name}"' for table in Base.metadata.sorted_tables)
        connexion.execute(text(f"TRUNCATE {tables} RESTART IDENTITY CASCADE"))


@pytest.fixture(autouse=True)
def compteur_questions_a_zero():
    limite_questions.reinitialiser()


@pytest.fixture
def client():
    app.dependency_overrides[get_client_ia] = FauxClientIA
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def db():
    with SessionLocal() as session:
        yield session


@pytest.fixture
def numeros():
    """Unique suffixes for the columns that must not repeat."""
    return count(1)


@pytest.fixture
def creer_zone(db, numeros):
    def _creer():
        service = ZoneServiceImpl(db, ZoneRepository(db))
        return service.create(ZoneCreate(nom="Zone test", code_postal=f"{next(numeros):05d}"))

    return _creer


@pytest.fixture
def creer_livreur(db, creer_zone):
    def _creer():
        zones = ZoneServiceImpl(db, ZoneRepository(db))
        service = LivreurServiceImpl(db, LivreurRepository(db), zones)
        return service.create(LivreurCreate(
            nom="Livreur", prenom="Test", telephone="0600000000",
            vehicule="Camionnette", id_zone=creer_zone().id,
        ))

    return _creer


@pytest.fixture
def creer_client_expediteur(db, numeros):
    def _creer():
        service = ClientServiceImpl(db, ClientRepository(db))
        return service.create(ClientCreate(
            nom="Client", prenom="Test", email=f"fiche{next(numeros)}@example.com",
            telephone="0600000000", adresse="1 rue du Test",
        ))

    return _creer


@pytest.fixture
def creer_compte(db, numeros):
    """Account of a given role; pass id_livreur or id_client_expediteur as the role requires."""
    def _creer(role, **fiche):
        data = UtilisateurCreate(
            email=f"compte{next(numeros)}@example.com",
            mot_de_passe=MOT_DE_PASSE, role=role, **fiche,
        )
        compte = UtilisateurRepository(db).add(to_entity(data, hash_password(data.mot_de_passe)))
        db.commit()
        return compte

    return _creer


@pytest.fixture
def entete_auth(client):
    def _entete(compte):
        reponse = client.post(
            "/auth/login", data={"username": compte.email, "password": MOT_DE_PASSE}
        )
        assert reponse.status_code == 200, reponse.text
        return {"Authorization": f"Bearer {reponse.json()['access_token']}"}

    return _entete
