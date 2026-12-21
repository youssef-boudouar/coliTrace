from enum import Enum
from app.core.database import Base
from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime
from sqlalchemy import Enum as SAEnum
from sqlalchemy import ForeignKey, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship


class RoleUtilisateur(Enum):
    GESTIONNAIRE = "GESTIONNAIRE"
    LIVREUR = "LIVREUR"
    CLIENT =  "CLIENT"


class Utilisateur(Base):
    __tablename__ = "utilisateurs"

    id : Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True)
    mot_de_passe_hash: Mapped[str] = mapped_column()
    role: Mapped[RoleUtilisateur] = mapped_column(
        SAEnum(RoleUtilisateur, name="role_utilisateur"))
    date_creation: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now())
    id_livreur: Mapped[int | None] = mapped_column(
        ForeignKey("livreurs.id", ondelete="RESTRICT"), unique=True) # refuses the deletion with an error (you should delete the acc first and just then you can delete the "livreur")
    id_client_expediteur: Mapped[int | None] = mapped_column(
        ForeignKey("clients.id", ondelete="RESTRICT"), unique=True)