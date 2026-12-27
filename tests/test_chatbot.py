from app.main import app
from app.modules.chatbot.client_ia import get_client_ia
from conftest import ClientIAEnPanne


def test_chatbot_is_503_when_the_ai_provider_is_down(client):
    app.dependency_overrides[get_client_ia] = ClientIAEnPanne

    reponse = client.post("/chatbot/messages", json={"question": "Où est mon colis ?"})

    assert reponse.status_code == 503
    assert reponse.json() == {
        "error": {"code": 503, "message": "Le service de chatbot est momentanément indisponible"}
    }
