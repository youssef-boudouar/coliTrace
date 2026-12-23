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

class PreuveNotAllowedException(BusinessRuleException):
    def __init__(self, colis_id: int, statut: Statut):
        super().__init__(
            f"Le colis {colis_id} est au statut {statut.value} : la preuve de livraison "
            f"n'est acceptée qu'au statut EN_TRANSIT"
        )

class InvalidPreuveFileException(BusinessRuleException):
    def __init__(self, reason: str):
        super().__init__(f"Fichier de preuve invalide : {reason}")

class PreuveRequiredException(BusinessRuleException):
    def __init__(self, colis_id: int):
        super().__init__(
            f"Le colis {colis_id} n'a pas de preuve de livraison : impossible de passer à LIVRE"
        )

class ColisNotEditableException(BusinessRuleException):
    def __init__(self, colis_id: int, statut: Statut):
        super().__init__(
            f"Le colis {colis_id} est au statut {statut.value} : la modification "
            f"n'est possible qu'au statut CREE"
        )

class ColisNotDeletableException(BusinessRuleException):
    def __init__(self, colis_id: int, statut: Statut):
        super().__init__(
            f"Le colis {colis_id} est au statut {statut.value} : la suppression "
            f"n'est possible qu'au statut CREE"
        )

class PrioriteLockedException(BusinessRuleException):
    def __init__(self, colis_id: int):
        super().__init__(
            f"Le colis {colis_id} est déjà LIVRE : sa priorité ne peut plus être modifiée"
        )


class InvalidDateRangeException(BusinessRuleException):
    def __init__(self):
        super().__init__("date_creation_min doit être antérieure ou égale à date_creation_max")


class NumeroSuiviNotFoundException(NotFoundException):
    def __init__(self, numero_suivi: str):
        super().__init__(f"Aucun colis avec le numéro de suivi {numero_suivi}")


class ColisIntrouvableException(NotFoundException):
    """Same answer whether the colis does not exist or belongs to someone else."""
    def __init__(self):
        super().__init__("Colis introuvable")
