from app.core.exceptions import BusinessRuleException, ForbiddenException, NotFoundException
from app.modules.colis.models import Statut

class ColisNotFoundException(NotFoundException):
    def __init__(self, colis_id: int):
        super().__init__(f"Colis {colis_id} introuvable")

class InvalidStatusTransitionException(BusinessRuleException):
    def __init__(self, current: Statut, target: Statut):
        super().__init__(
            f"Transition de statut invalide : {current.value} -> {target.value}"
        )

class LivreurZoneMismatchException(ForbiddenException):
    def __init__(self, livreur_id: int, livreur_zone: int, colis_zone: int):
        super().__init__(
            f"Le livreur {livreur_id} appartient à la zone {livreur_zone}, "
            f"le colis est dans la zone {colis_zone}"
        )

class ColisNotAssignableException(BusinessRuleException):
    def __init__(self, colis_id: int, statut: Statut):
        super().__init__(
            f"Le colis {colis_id} est au statut {statut.value} : l'affectation du livreur "
            f"n'est possible qu'aux statuts CREE, COLLECTE ou EN_STOCK"
        )
