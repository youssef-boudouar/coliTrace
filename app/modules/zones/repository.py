from sqlalchemy import func, select
from sqlalchemy.orm import Session
from app.modules.zones.models import Zone

class ZoneRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, zone_id: int) -> Zone | None:
        return self.db.get(Zone, zone_id)

    def get_by_code_postal(self, code_postal: str) -> Zone | None:
        return self.db.scalar(select(Zone).where(Zone.code_postal == code_postal))

    def find_all(self, page: int, size: int, q: str | None) -> tuple[list[Zone], int]:
        stmt = select(Zone)
        if q:
            stmt = stmt.where(Zone.nom.ilike(f"%{q}%"))
        total = self.db.scalar(select(func.count()).select_from(stmt.subquery()))
        rows = self.db.scalars(
            stmt.order_by(Zone.id).offset((page - 1) * size).limit(size)
        ).all()
        return list(rows), total

    def add(self, zone: Zone) -> Zone:
        self.db.add(zone)
        self.db.flush()      
        return zone

    def delete(self, zone: Zone) -> None:
        self.db.delete(zone)
        self.db.flush()