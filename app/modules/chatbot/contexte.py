from app.modules.suivi.schemas import SuiviRead


def construire_contexte(suivi: SuiviRead) -> str:
    lignes = [f"Statut actuel : {suivi.statut.value}", "Historique :"]
    for etape in suivi.etapes:
        date = etape.date.strftime("%d/%m/%Y %H:%M")
        lignes.append(f"- {etape.statut.value} le {date}")
    return "\n".join(lignes)