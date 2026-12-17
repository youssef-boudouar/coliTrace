import enum
from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime
from sqlalchemy import Enum as SAEnum
from sqlalchemy import ForeignKey, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Statut(str, enum.Enum):
    CREE = "CREE"
    COLLECTE = "COLLECTE"
    EN_STOCK = "EN_STOCK"
    EN_TRANSIT = "EN_TRANSIT"
    LIVRE = "LIVRE"


class Priorite(str, enum.Enum):
    BASSE = "BASSE"
    NORMALE = "NORMALE"
    HAUTE = "HAUTE"


class Colis(Base):
    __tablename__ = "colis"

    id: Mapped[int] = mapped_column(primary_key=True)
    numero_suivi: Mapped[str] = mapped_column(String(20), unique=True)
    description: Mapped[str] = mapped_column(String(500))
    poids: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    statut: Mapped[Statut] = mapped_column(
        SAEnum(Statut, native_enum=False, length=20), default=Statut.CREE)
    priorite: Mapped[Priorite] = mapped_column(
        SAEnum(Priorite, native_enum=False, length=20), default=Priorite.NORMALE)
    ville_destination: Mapped[str] = mapped_column(String(100))
    date_creation: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()) # autofill the date when the row is inserted
    chemin_preuve_livraison: Mapped[str | None] = mapped_column(String(255))

    id_client_expediteur: Mapped[int] = mapped_column(ForeignKey("clients.id"))
    id_destinataire: Mapped[int] = mapped_column(ForeignKey("destinataires.id"))
    id_zone: Mapped[int] = mapped_column(ForeignKey("zones.id"))
    id_livreur: Mapped[int | None] = mapped_column(ForeignKey("livreurs.id"))  

    historiques: Mapped[list["HistoriqueLivraison"]] = relationship(
        cascade="all, delete-orphan",
        order_by="HistoriqueLivraison.id",
    )


class HistoriqueLivraison(Base):
    __tablename__ = "historique_livraisons"

    id: Mapped[int] = mapped_column(primary_key=True)
    id_colis: Mapped[int] = mapped_column(ForeignKey("colis.id"))
    statut: Mapped[Statut] = mapped_column(SAEnum(Statut, native_enum=False, length=20))
    date_changement: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    commentaire: Mapped[str | None] = mapped_column(String(500))