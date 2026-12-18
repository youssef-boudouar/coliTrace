from app.modules.colis.exceptions import InvalidStatusTransitionException
from app.modules.colis.models import Statut

# each statut can only move forward to the next one: no skipping, no going back
TRANSITIONS: dict[Statut, set[Statut]] = {
    Statut.CREE: {Statut.COLLECTE},
    Statut.COLLECTE: {Statut.EN_STOCK},
    Statut.EN_STOCK: {Statut.EN_TRANSIT},
    Statut.EN_TRANSIT: {Statut.LIVRE},
    Statut.LIVRE: set(),
}


def check_transition(current: Statut, target: Statut) -> None:
    if target not in TRANSITIONS[current]:
        raise InvalidStatusTransitionException(current, target)
