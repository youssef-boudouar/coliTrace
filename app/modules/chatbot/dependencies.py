from fastapi import Depends

from app.modules.chatbot.client_ia import ClientIA, get_client_ia
from app.modules.chatbot.limite import LimiteQuestions, get_limite_questions
from app.modules.chatbot.service import ChatbotService
from app.modules.suivi.dependencies import get_suivi_service
from app.modules.suivi.service import SuiviService


def get_chatbot_service(
    suivi_service: SuiviService = Depends(get_suivi_service),
    client_ia: ClientIA = Depends(get_client_ia),
    limite: LimiteQuestions = Depends(get_limite_questions),
) -> ChatbotService:
    return ChatbotService(suivi_service, client_ia, limite)