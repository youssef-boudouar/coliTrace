from datetime import datetime
from pydantic import BaseModel
from app.modules.colis.models import Statut

# public data only: no client, destinataire, address, phone or email
class SuiviHistoriqueRead(BaseModel):
    statut: Statut
    date: datetime
    commentaire: str | None

class SuiviRead(BaseModel):
    numero_suivi: str
    statut: Statut
    historique: list[SuiviHistoriqueRead]
