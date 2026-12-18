from app.modules.colis.models import Colis
from app.modules.colis.schemas import ColisCreate, ColisDetail, ColisRead

def to_entity(data: ColisCreate, numero_suivi: str) -> Colis:
    return Colis(**data.model_dump(), numero_suivi=numero_suivi)

def to_read(colis: Colis) -> ColisRead:
    return ColisRead.model_validate(colis)

def to_detail(colis: Colis) -> ColisDetail:
    return ColisDetail.model_validate(colis)
