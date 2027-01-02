class SDMSException(Exception):
    """Base class for every business error in the project."""

    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


class NotFoundException(SDMSException):
    """A resource does not exist"""


class ConflictException(SDMSException):
    """The request conflicts with the current state or with existing data"""


class ForbiddenException(SDMSException):
    """This actor is not allowed to do this"""


class BusinessRuleException(SDMSException):
    """A business rule is not respected"""

class UnauthorizedException(SDMSException):
    """the request lacks valid authentication credentials"""
class ServiceUnavailableException(SDMSException):
    """503: an external service we depend on is down."""
class ChatbotIndisponibleException(ServiceUnavailableException):
    def __init__(self):
        super().__init__("Le service de chatbot est momentanément indisponible")

class TooManyRequestsException(SDMSException):
    """429: a usage limit is reached."""

class LimiteChatbotAtteinteException(TooManyRequestsException):
    def __init__(self):
        super().__init__("Trop de questions en ce moment. Réessayez dans quelques minutes.")

class InvalidCredentialsException(UnauthorizedException):
    def __init__(self):
        super().__init__("Email ou mot de passe incorrect")

class AuthenticationRequiredException(UnauthorizedException):
    def __init__(self):
        super().__init__("Authentification requise")


class InvalidTokenException(UnauthorizedException):
    def __init__(self):
        super().__init__("Jeton invalide ou expiré")
