from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.modules.utilisateurs.models import Utilisateur


class ClientExpediteur(Base):
    __tablename__ = "clients"

    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(100))
    prenom: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(255), unique=True)
    telephone: Mapped[str] = mapped_column(String(20))
    adresse: Mapped[str] = mapped_column(String(255))

    # the account (if any) that points to this fiche; read-only, the FK lives on utilisateurs
    compte: Mapped[Utilisateur | None] = relationship(
        foreign_keys=[Utilisateur.id_client_expediteur], uselist=False, viewonly=True
    )
