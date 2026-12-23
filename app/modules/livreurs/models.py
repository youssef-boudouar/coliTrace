from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.modules.utilisateurs.models import Utilisateur


class Livreur(Base):
    __tablename__ = "livreurs"

    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(100))
    prenom: Mapped[str] = mapped_column(String(100))
    telephone: Mapped[str] = mapped_column(String(20))
    vehicule: Mapped[str] = mapped_column(String(100))
    id_zone: Mapped[int] = mapped_column(ForeignKey("zones.id"))

    # the account (if any) that points to this fiche; read-only, the FK lives on utilisateurs
    compte: Mapped[Utilisateur | None] = relationship(
        foreign_keys=[Utilisateur.id_livreur], uselist=False, viewonly=True
    )
