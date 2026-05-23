from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "HCP CRM AI"
    DEBUG: bool = True
    SECRET_KEY: str = "change_me"
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/hcp_crm_db"
    GROQ_API_KEY: str = ""

    class Config:
        env_file = ".env"

settings = Settings()
