from concurrent.futures import ThreadPoolExecutor

import pytest

from app.core.exceptions import LimiteChatbotAtteinteException
from app.main import app
from app.modules.chatbot.client_ia import ClientIA, get_client_ia
from app.modules.chatbot.limite import LimiteQuestions, limite_questions

QUESTION = {"question": "Comment suivre un colis ?"}


class FausseHorloge:
    def __init__(self):
        self.maintenant = 1000.0

    def __call__(self) -> float:
        return self.maintenant


@pytest.fixture
def horloge(monkeypatch):
    fausse = FausseHorloge()
    monkeypatch.setattr(limite_questions, "horloge", fausse)
    return fausse


@pytest.fixture
def appels_ia(client):
    """The questions that really reached the (fake) AI provider."""
    appels = []

    class ClientIAEspion(ClientIA):
        def envoyer(self, messages: list[dict]) -> str:
            appels.append(messages)
            return "Réponse"

    app.dependency_overrides[get_client_ia] = ClientIAEspion
    return appels


def test_30_questions_are_accepted_then_429_without_calling_the_ai(client, horloge, appels_ia):
    codes = [client.post("/chatbot/messages", json=QUESTION).status_code for _ in range(30)]
    refus = client.post("/chatbot/messages", json=QUESTION)

    assert codes == [200] * 30
    assert refus.status_code == 429
    assert refus.json() == {"error": {
        "code": 429,
        "message": "Trop de questions en ce moment. Réessayez dans quelques minutes.",
    }}
    assert len(appels_ia) == 30


def test_questions_are_accepted_again_after_the_period(client, horloge, appels_ia):
    for _ in range(30):
        client.post("/chatbot/messages", json=QUESTION)

    horloge.maintenant += 599
    assert client.post("/chatbot/messages", json=QUESTION).status_code == 429
    horloge.maintenant += 1
    assert client.post("/chatbot/messages", json=QUESTION).status_code == 200


def test_a_question_that_never_reaches_the_ai_is_not_counted(client, horloge, appels_ia):
    for _ in range(31):
        inconnu = {**QUESTION, "numero_suivi": "COL-0000000000"}
        assert client.post("/chatbot/messages", json=inconnu).status_code == 404

    assert client.post("/chatbot/messages", json=QUESTION).status_code == 200


@pytest.mark.unit
def test_simultaneous_questions_never_exceed_the_limit():
    limite = LimiteQuestions(maximum=30, periode=600)

    def acceptee(_) -> bool:
        try:
            limite.verifier()
            return True
        except LimiteChatbotAtteinteException:
            return False

    with ThreadPoolExecutor(max_workers=20) as pool:
        assert sum(pool.map(acceptee, range(500))) == 30
