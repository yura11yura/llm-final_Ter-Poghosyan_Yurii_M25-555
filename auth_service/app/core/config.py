from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    """Класс конфигурации приложения, загружающий настройки из переменных окружения."""
    app_name: str
    env: str
    sqlite_path: str
    jwt_secret: str
    jwt_alg: str
    access_token_expire_minutes: int

    model_config = SettingsConfigDict(env_file=".env")

settings = Settings()