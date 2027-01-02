from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str

    jwt_secret_key: str  # no default: the app must not start without it
    jwt_expire_minutes: int = 60

    groq_api_key: str = ""
    groq_model: str = "openai/gpt-oss-20b"
    groq_timeout_seconds: int = 15

    # public chatbot: questions accepted per period, all visitors together
    chatbot_max_questions: int = Field(default=30, ge=0)
    chatbot_periode_secondes: int = Field(default=600, gt=0)

    # client whose old parcels app.scripts.nettoyer_demo deletes; empty = no cleanup.
    # Kept as text so that a wrong value only fails the cleanup, not the API.
    demo_visitor_client_id: str = ""

    # browser origins allowed to call the API; JSON list in .env
    cors_origins: list[str] = ["http://localhost:5173"]

    @field_validator("database_url")
    @classmethod
    def utiliser_psycopg(cls, url: str) -> str:
        """Hosts give postgres:// or postgresql://, SQLAlchemy needs the psycopg driver name."""
        for prefixe in ("postgres://", "postgresql://"):
            if url.startswith(prefixe):
                return "postgresql+psycopg://" + url.removeprefix(prefixe)
        return url

    model_config = SettingsConfigDict(env_file=".env") # where to find the file

settings = Settings()