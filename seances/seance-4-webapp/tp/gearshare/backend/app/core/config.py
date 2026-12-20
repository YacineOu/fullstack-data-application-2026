from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str          # obligatoire : le backend refuse de démarrer sans elle
    sql_echo: bool = False


settings = Settings()
