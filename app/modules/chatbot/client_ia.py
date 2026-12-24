from abc import ABC, abstractmethod
import httpx
from app.core.config import settings
import logging
from app.core.exceptions import ChatbotIndisponibleException

logger = logging.getLogger(__name__)


class ClientIA(ABC):
    """What the chatbot needs from any AI provider."""

    @abstractmethod
    def envoyer(self, messages: list[dict]) -> str:
        """Send the conversation, return the model's text answer."""

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

class GroqClientIA(ClientIA):
    def envoyer(self, messages: list[dict]) -> str:
        if not settings.groq_api_key:
            logger.error("Groq API key is not configured")
            raise ChatbotIndisponibleException()
        try:
            reponse = httpx.post(GROQ_URL,
                        headers={"Authorization": f"Bearer {settings.groq_api_key}"},
                        json={"model": settings.groq_model, "messages": messages},
                        timeout=settings.groq_timeout_seconds,)    
            reponse.raise_for_status()
            return reponse.json()["choices"][0]["message"]["content"]
        except httpx.TimeoutException:
            logger.warning("Groq request timed out")
            raise ChatbotIndisponibleException()
        except httpx.HTTPStatusError as erreur:
            logger.warning("Groq returned status %s", erreur.response.status_code)
            raise ChatbotIndisponibleException()
        except httpx.RequestError:
            logger.warning("Groq network error")
            raise ChatbotIndisponibleException()
        except (KeyError, IndexError, ValueError):
            logger.warning("Groq answer has an unexpected format")
            raise ChatbotIndisponibleException()

def get_client_ia() -> ClientIA:
    return  GroqClientIA()   