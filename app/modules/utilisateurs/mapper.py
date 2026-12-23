from app.modules.utilisateurs.models import Utilisateur
from app.modules.utilisateurs.schemas import UtilisateurCreate, UtilisateurResponse

def to_read(utilisateur: Utilisateur) -> UtilisateurResponse:
    return UtilisateurResponse.model_validate(utilisateur)

def to_entity(data: UtilisateurCreate, mot_de_passe_hash: str) -> Utilisateur:
    return Utilisateur(
        email=data.email,
        mot_de_passe_hash=mot_de_passe_hash,
        role=data.role,
        id_livreur=data.id_livreur,
        id_client_expediteur=data.id_client_expediteur,
    )
