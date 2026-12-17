from app.modules.livreurs.models import Livreur
from app.modules.livreurs.schemas import LivreurCreate, LivreurRead

def to_entity(data: LivreurCreate) -> Livreur:
    return Livreur(**data.model_dump())

def to_read(livreur: Livreur) -> LivreurRead:
    return LivreurRead.model_validate(livreur)
