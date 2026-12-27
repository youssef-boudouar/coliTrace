from app.modules.utilisateurs.models import RoleUtilisateur


def test_clients_without_token_is_401(client):
    reponse = client.get("/clients")

    assert reponse.status_code == 401


def test_livreur_only_sees_his_own_colis(client, creer_livreur, creer_compte, entete_auth):
    moi = creer_livreur()
    autre = creer_livreur()
    entete = entete_auth(creer_compte(RoleUtilisateur.LIVREUR, id_livreur=moi.id))

    assert client.get(f"/livreurs/{autre.id}/colis", headers=entete).status_code == 403
    assert client.get(f"/livreurs/{moi.id}/colis", headers=entete).status_code == 200
