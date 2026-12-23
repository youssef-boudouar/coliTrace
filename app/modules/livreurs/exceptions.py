from app.core.exceptions import ConflictException, NotFoundException

class LivreurNotFoundException(NotFoundException):
    def __init__(self, livreur_id: int):
        super().__init__(f"Livreur {livreur_id} introuvable")

class LivreurInUseException(ConflictException):
    def __init__(self, livreur_id: int):
        super().__init__(f"Le livreur {livreur_id} est utilisé et ne peut pas être supprimé")

class LivreurHasAccountException(ConflictException):
    def __init__(self, livreur_id: int):
        super().__init__(
            f"Le livreur {livreur_id} a encore un compte utilisateur : supprimez d'abord le compte"
        )
