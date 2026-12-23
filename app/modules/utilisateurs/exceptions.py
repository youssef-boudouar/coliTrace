from app.core.exceptions import NotFoundException, ConflictException


class UtilisateurNotFoundException(NotFoundException):
    def __init__(self, utilisateur_id: int):
        super().__init__(f"Utilisateur {utilisateur_id} introuvable")

class EmailAlreadyExistsException(ConflictException):
    def __init__(self, email: str):
        super().__init__(f"L'email {email} est deja utilisé")

class FicheAlreadyLinkedException(ConflictException):
    def __init__(self, fiche: str, fiche_id: int):
        super().__init__(f"Le {fiche} {fiche_id} a déjà un compte utilisateur")

class SelfDeletionException(ConflictException):
    def __init__(self):
        super().__init__("Un gestionnaire ne peut pas supprimer son propre compte")

class LivreurHasPendingColisException(ConflictException):
    def __init__(self, livreur_id: int, count: int):
        super().__init__(
            f"Le livreur {livreur_id} a encore {count} colis non livré(s) : "
            "le compte ne peut pas être supprimé"
        )
