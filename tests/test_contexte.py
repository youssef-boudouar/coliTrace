from datetime import datetime

import pytest

from app.modules.chatbot.contexte import construire_contexte
from app.modules.colis.models import Statut
from app.modules.suivi.schemas import SuiviEtapeRead, SuiviRead

pytestmark = pytest.mark.unit


def test_construire_contexte_has_status_and_dates_but_no_personal_data():
    suivi = SuiviRead(
        numero_suivi="CT-SECRET-123",
        statut=Statut.COLLECTE,
        etapes=[
            SuiviEtapeRead(statut=Statut.CREE, date=datetime(2026, 3, 1, 9, 15)),
            SuiviEtapeRead(statut=Statut.COLLECTE, date=datetime(2026, 3, 2, 14, 30)),
        ],
    )

    texte = construire_contexte(suivi)

    assert suivi.numero_suivi not in texte
    # exact match: any extra field (name, address, phone, email...) would break it
    assert texte == (
        "Statut actuel : COLLECTE\n"
        "Historique :\n"
        "- CREE le 01/03/2026 09:15\n"
        "- COLLECTE le 02/03/2026 14:30"
    )
