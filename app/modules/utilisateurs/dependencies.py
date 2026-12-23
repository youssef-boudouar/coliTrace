from fastapi import Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.modules.utilisateurs.repository import UtilisateurRepository
from app.modules.utilisateurs.service import UtilisateurService
from app.modules.utilisateurs.service_impl import UtilisateurServiceImpl

def get_utilisateur_service(db: Session = Depends(get_db)) -> UtilisateurService:
    return UtilisateurServiceImpl(UtilisateurRepository(db))
