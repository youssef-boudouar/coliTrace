from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from sqlalchemy import select

from app.core.config import settings
from app.modules.colis import storage
from app.modules.colis.models import Colis, HistoriqueLivraison, Statut
from app.modules.destinataires.models import Destinataire
from app.scripts import nettoyer_demo


@pytest.fixture
def creer_colis(db, creer_zone, numeros, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)   # proof files go to a temporary uploads/ folder

    def _creer(id_client: int, heures: float) -> Colis:
        destinataire = Destinataire(
            nom="Test", prenom="Test", email="d@example.com", telephone="0600000000", adresse="Rue",
        )
        db.add(destinataire)
        db.flush()
        colis = Colis(
            numero_suivi=f"COL-{next(numeros):010d}", description="Test", poids=1,
            statut=Statut.LIVRE, ville_destination="Fès", id_client_expediteur=id_client,
            id_destinataire=destinataire.id, id_zone=creer_zone().id,
            date_creation=datetime.now(timezone.utc) - timedelta(hours=heures),
            chemin_preuve_livraison=storage.save_file(b"preuve", ".pdf"),
            historiques=[HistoriqueLivraison(statut=Statut.CREE)],
        )
        db.add(colis)
        db.commit()
        return colis

    return _creer


def test_only_old_parcels_of_the_visitor_are_deleted(
    db, creer_client_expediteur, creer_colis, monkeypatch, capsys
):
    visiteur, autre = creer_client_expediteur().id, creer_client_expediteur().id
    ancien = creer_colis(visiteur, heures=25)
    gardes = [creer_colis(visiteur, heures=23), creer_colis(autre, heures=1000)]
    preuve_ancienne = Path(ancien.chemin_preuve_livraison)
    ids_gardes = {c.id for c in gardes}
    preuves_gardees = [Path(c.chemin_preuve_livraison) for c in gardes]
    monkeypatch.setattr(settings, "demo_visitor_client_id", str(visiteur))

    assert nettoyer_demo.main() == 0

    db.expire_all()
    assert set(db.scalars(select(Colis.id))) == ids_gardes
    assert set(db.scalars(select(HistoriqueLivraison.id_colis))) == ids_gardes
    assert not preuve_ancienne.exists()
    assert all(p.exists() for p in preuves_gardees)
    assert "1 colis supprimé" in capsys.readouterr().out


def test_nothing_is_deleted_when_the_setting_is_empty(
    db, creer_client_expediteur, creer_colis, monkeypatch
):
    creer_colis(creer_client_expediteur().id, heures=1000)
    monkeypatch.setattr(settings, "demo_visitor_client_id", "")

    assert nettoyer_demo.main() == 0
    assert len(db.scalars(select(Colis.id)).all()) == 1


@pytest.mark.unit
def test_an_error_is_reported_without_a_crash(monkeypatch, capsys):
    monkeypatch.setattr(settings, "demo_visitor_client_id", "pas-un-nombre")

    assert nettoyer_demo.main() == 1
    assert "échec (ValueError)" in capsys.readouterr().err
