import threading
import time
from collections import deque
from collections.abc import Callable

from app.core.config import settings
from app.core.exceptions import LimiteChatbotAtteinteException


class LimiteQuestions:
    """At most `maximum` questions in any window of `periode` seconds, all visitors together.

    Counted in memory: the limit only holds while the API runs with a single worker.
    """

    def __init__(
        self, maximum: int, periode: float, horloge: Callable[[], float] = time.monotonic
    ):
        self.maximum = maximum
        self.periode = periode
        self.horloge = horloge
        self._instants: deque[float] = deque()
        self._verrou = threading.Lock()   # FastAPI runs the route in several threads

    def verifier(self) -> None:
        """Count one question, or raise if the limit is reached."""
        with self._verrou:
            maintenant = self.horloge()
            while self._instants and maintenant - self._instants[0] >= self.periode:
                self._instants.popleft()
            if len(self._instants) >= self.maximum:
                raise LimiteChatbotAtteinteException()
            self._instants.append(maintenant)

    def reinitialiser(self) -> None:
        with self._verrou:
            self._instants.clear()


limite_questions = LimiteQuestions(
    settings.chatbot_max_questions, settings.chatbot_periode_secondes
)


def get_limite_questions() -> LimiteQuestions:
    return limite_questions
