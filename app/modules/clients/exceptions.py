from app.core.exceptions import ConflictException, NotFoundException

class ClientNotFoundException(NotFoundException):
    def __init__(self, client_id: int):
        super().__init__(f"Client {client_id} introuvable")

class ClientEmailAlreadyExistsException(ConflictException):
    def __init__(self, email: str):
        super().__init__(f"L'email {email} existe déjà")

class ClientInUseException(ConflictException):
    def __init__(self, client_id: int):
        super().__init__(f"Le client {client_id} est utilisé et ne peut pas être supprimé")

class ClientHasAccountException(ConflictException):
    def __init__(self, client_id: int):
        super().__init__(
            f"Le client {client_id} a encore un compte utilisateur : supprimez d'abord le compte"
        )
