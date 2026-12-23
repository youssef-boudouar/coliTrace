from fastapi import Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.modules.clients.dependencies import get_client_service
from app.modules.clients.service import ClientService
from app.modules.colis.dependencies import get_colis_service
from app.modules.colis.service import ColisService
from app.modules.livreurs.dependencies import get_livreur_service
from app.modules.livreurs.service import LivreurService
from app.modules.utilisateurs.repository import UtilisateurRepository
from app.modules.utilisateurs.service import UtilisateurService
from app.modules.utilisateurs.service_impl import UtilisateurServiceImpl

def get_utilisateur_service(
    db: Session = Depends(get_db),
    livreur_service: LivreurService = Depends(get_livreur_service),
    client_service: ClientService = Depends(get_client_service),
    colis_service: ColisService = Depends(get_colis_service),
) -> UtilisateurService:
    return UtilisateurServiceImpl(
        db, UtilisateurRepository(db), livreur_service, client_service, colis_service
    )
