import enum
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field
from app.modules.colis.models import Priorite, Statut

class ColisCreate(BaseModel):
    description: str = Field(min_length=1, max_length=500)
    poids: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    priorite: Priorite = Priorite.NORMALE
    ville_destination: str = Field(min_length=1, max_length=100)
    id_client_expediteur: int
    id_destinataire: int
    id_zone: int

class ColisCreateClient(BaseModel):
    """Body for POST /clients/{client_id}/colis: the client id comes from the path only."""
    description: str = Field(min_length=1, max_length=500)
    poids: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    priorite: Priorite = Priorite.NORMALE
    ville_destination: str = Field(min_length=1, max_length=100)
    id_destinataire: int
    id_zone: int

class ColisRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    numero_suivi: str
    description: str
    poids: Decimal
    statut: Statut
    priorite: Priorite
    ville_destination: str
    date_creation: datetime
    chemin_preuve_livraison: str | None
    id_client_expediteur: int
    id_destinataire: int
    id_zone: int
    id_livreur: int | None

class HistoriqueRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    statut: Statut
    date_changement: datetime
    commentaire: str | None

class ColisDetail(ColisRead):
    historiques: list[HistoriqueRead]

class StatutChange(BaseModel):
    statut: Statut
    commentaire: str | None = Field(default=None, max_length=500)

class LivreurAssign(BaseModel):
    id_livreur: int


class PrioriteChange(BaseModel):
    priorite: Priorite



class SortField(str, enum.Enum):
    """Whitelist of the columns GET /colis can be sorted on."""
    DATE_CREATION = "date_creation"
    PRIORITE = "priorite"
    STATUT = "statut"


class SortOrder(str, enum.Enum):
    ASC = "asc"
    DESC = "desc"


@dataclass
class ColisFilters:
    statut: Statut | None = None
    priorite: Priorite | None = None
    id_zone: int | None = None
    id_livreur: int | None = None
    id_client_expediteur: int | None = None
    date_creation_min: datetime | None = None
    date_creation_max: datetime | None = None
