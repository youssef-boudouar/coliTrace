from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str

    jwt_secret_key: str  # no default: the app must not start without it
    jwt_expire_minutes: int = 60

    groq_api_key: str = ""
    groq_model: str = "openai/gpt-oss-20b"
    groq_timeout_seconds: int = 15

    # browser origins allowed to call the API; JSON list in .env
    cors_origins: list[str] = ["http://localhost:5173"]

    model_config = SettingsConfigDict(env_file=".env") # where to find the file

settings = Settings()