from app.core.exceptions import NotFoundException, ConflictException


class UtilisateurNotFoundException(NotFoundException):
    def __init__(self, utilisateur_id: int):
        super().__init__(f"Utilisateur {utilisateur_id} introuvable")

class EmailAlreadyExistsException(ConflictException):
    def __init__(self, email: str):
        super().__init__(f"L'email {email} est deja utilisé")