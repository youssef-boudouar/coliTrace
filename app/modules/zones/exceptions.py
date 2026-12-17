from app.core.exceptions import ConflictException, NotFoundException

class ZoneNotFoundException(NotFoundException):
    def __init__(self, zone_id: int):
        super().__init__(f"Zone {zone_id} introuvable")

class ZoneCodePostalAlreadyExistsException(ConflictException):
    def __init__(self, code_postal: str):
        super().__init__(f"Le code postal {code_postal} existe déjà")

class ZoneInUseException(ConflictException):
    def __init__(self, zone_id: int):
        super().__init__(f"La zone {zone_id} est utilisée et ne peut pas être supprimée")