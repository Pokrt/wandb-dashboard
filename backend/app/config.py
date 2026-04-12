from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    wandb_api_key: str
    wandb_entity: str
    wandb_project: str
    cache_ttl_seconds: int = 300

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


settings = Settings()
