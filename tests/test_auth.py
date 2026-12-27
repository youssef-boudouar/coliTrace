from app.modules.utilisateurs.models import RoleUtilisateur
from conftest import MOT_DE_PASSE


def test_login_returns_an_access_token(client, creer_compte):
    compte = creer_compte(RoleUtilisateur.GESTIONNAIRE)

    reponse = client.post(
        "/auth/login", data={"username": compte.email, "password": MOT_DE_PASSE}
    )

    assert reponse.status_code == 200
    assert reponse.json()["access_token"]
