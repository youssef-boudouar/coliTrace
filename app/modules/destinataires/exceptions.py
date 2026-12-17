from app.core.exceptions import ConflictException, NotFoundException

class DestinataireNotFoundException(NotFoundException):
    def __init__(self, destinataire_id: int):
        super().__init__(f"Destinataire {destinataire_id} introuvable")

class DestinataireInUseException(ConflictException):
    def __init__(self, destinataire_id: int):
        super().__init__(f"Le destinataire {destinataire_id} est utilisé et ne peut pas être supprimé")
