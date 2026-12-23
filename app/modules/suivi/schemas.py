from datetime import datetime
from pydantic import BaseModel
from app.modules.colis.models import Statut

# public data only: no comment, id, name, address, phone, email, livreur, client or zone
class SuiviEtapeRead(BaseModel):
    statut: Statut
    date: datetime

class SuiviRead(BaseModel):
    numero_suivi: str
    statut: Statut
    etapes: list[SuiviEtapeRead]
