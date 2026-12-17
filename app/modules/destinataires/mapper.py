from app.modules.destinataires.models import Destinataire
from app.modules.destinataires.schemas import DestinataireCreate, DestinataireRead

def to_entity(data: DestinataireCreate) -> Destinataire:
    return Destinataire(**data.model_dump())

def to_read(destinataire: Destinataire) -> DestinataireRead:
    return DestinataireRead.model_validate(destinataire)
