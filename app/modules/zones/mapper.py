from app.modules.zones.models import Zone
from app.modules.zones.schemas import ZoneCreate, ZoneRead

def to_entity(data: ZoneCreate) -> Zone:
    return Zone(**data.model_dump())

def to_read(zone: Zone) -> ZoneRead:
    return ZoneRead.model_validate(zone)