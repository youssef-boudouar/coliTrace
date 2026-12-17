from app.modules.clients.models import ClientExpediteur
from app.modules.clients.schemas import ClientCreate, ClientRead

def to_entity(data: ClientCreate) -> ClientExpediteur:
    return ClientExpediteur(**data.model_dump())

def to_read(client: ClientExpediteur) -> ClientRead:
    return ClientRead.model_validate(client)
