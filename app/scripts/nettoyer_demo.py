"""Delete the old parcels of the demo visitor: python -m app.scripts.nettoyer_demo

Only touches the client given by DEMO_VISITOR_CLIENT_ID. Does nothing if it is empty.
"""
import sys
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.config import settings
from app.core.database import SessionLocal
# Import every model so the foreign keys of colis resolve outside the FastAPI app.
from app.modules.clients import models as _clients_models  # noqa: F401
from app.modules.colis import storage
from app.modules.colis.models import Colis
from app.modules.destinataires import models as _destinataires_models  # noqa: F401
from app.modules.livreurs import models as _livreurs_models  # noqa: F401
from app.modules.zones import models as _zones_models  # noqa: F401

AGE_MAXIMUM = timedelta(hours=24)


def nettoyer(db: Session, id_client: int) -> int:
    """Delete this client's parcels older than 24 hours and return how many."""
    anciens = db.scalars(
        select(Colis)
        .options(selectinload(Colis.historiques))
        .where(
            Colis.id_client_expediteur == id_client,
            Colis.date_creation < datetime.now(timezone.utc) - AGE_MAXIMUM,
        )
    ).all()
    preuves = [c.chemin_preuve_livraison for c in anciens if c.chemin_preuve_livraison]
    for colis in anciens:
        db.delete(colis)   # historiques are removed by the cascade
    db.commit()

    # after the commit, so that a parcel still in the database never loses its proof
    for preuve in preuves:
        try:
            storage.delete_file(preuve)
        except OSError as e:
            print(f"Nettoyage démo : preuve non supprimée ({type(e).__name__}).", file=sys.stderr)
    return len(anciens)


def main() -> int:
    id_client = settings.demo_visitor_client_id.strip()
    if not id_client:
        print("Nettoyage démo : DEMO_VISITOR_CLIENT_ID est vide, rien à faire.")
        return 0
    try:
        with SessionLocal() as db:
            nombre = nettoyer(db, int(id_client))
    except Exception as e:
        # the type only: the full message could show connection details in the logs
        print(f"Nettoyage démo : échec ({type(e).__name__}).", file=sys.stderr)
        return 1
    print(f"Nettoyage démo : {nombre} colis supprimé(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
