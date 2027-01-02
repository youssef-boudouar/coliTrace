from app.modules.chatbot.client_ia import ClientIA
from app.modules.chatbot.contexte import construire_contexte
from app.modules.chatbot.limite import LimiteQuestions
from app.modules.chatbot.prompt import charger_prompt_systeme
from app.modules.chatbot.schemas import QuestionChatbot, ReponseChatbot
from app.modules.suivi.service import SuiviService


class ChatbotService:
    def __init__(
        self, suivi_service: SuiviService, client_ia: ClientIA, limite: LimiteQuestions
    ):
        self.suivi_service = suivi_service
        self.client_ia = client_ia
        self.limite = limite

    def repondre(self, question: QuestionChatbot) -> ReponseChatbot:
        messages = [{"role": "system", "content": charger_prompt_systeme()}]
        if question.numero_suivi:
            suivi = self.suivi_service.get(question.numero_suivi)
            messages.append({"role": "system", "content": construire_contexte(suivi)})
        messages.append({"role": "user", "content": question.question})
        self.limite.verifier()   # last step before the AI: only real calls are counted
        reponse = self.client_ia.envoyer(messages)
        return ReponseChatbot(reponse=reponse)