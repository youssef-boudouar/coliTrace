from app.modules.colis.schemas import ColisDetail
from app.modules.suivi.schemas import SuiviHistoriqueRead, SuiviRead

def to_suivi(colis: ColisDetail) -> SuiviRead:
    return SuiviRead(
        numero_suivi=colis.numero_suivi,
        statut=colis.statut,
        historique=[
            SuiviHistoriqueRead(statut=h.statut, date=h.date_changement, commentaire=h.commentaire)
            for h in colis.historiques
        ],
    )
