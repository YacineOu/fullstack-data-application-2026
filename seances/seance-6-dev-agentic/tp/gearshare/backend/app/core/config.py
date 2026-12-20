from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str          # obligatoire : le backend refuse de démarrer sans elle
    sql_echo: bool = False

    # Séance 5 : pas de valeur par défaut, le backend refuse de démarrer sans secret.
    jwt_secret: str
    jwt_expire_minutes: int = 60

    # Base dédiée aux tests (séance 4, §9.1) : jamais la base de développement.
    test_database_url: str | None = None


settings = Settings()
