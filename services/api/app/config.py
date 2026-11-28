from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "../../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    api_host: str = "127.0.0.1"
    api_port: int = 8000
    database_url: str = "postgresql+asyncpg://queuezero:queuezero_dev@localhost:15432/queuezero"
    customer_web_base_url: str = Field(
        default="http://localhost:3000",
        validation_alias=AliasChoices("CUSTOMER_WEB_BASE_URL", "NEXT_PUBLIC_CUSTOMER_WEB_URL"),
    )
    whatsapp_enabled: bool = Field(default=False, validation_alias="WHATSAPP_ENABLED")
    sms_enabled: bool = Field(default=False, validation_alias="SMS_ENABLED")
    reception_api_key: str = Field(default="", validation_alias="RECEPTION_API_KEY")
    cors_origins: str = Field(
        default="http://localhost:3000",
        validation_alias=AliasChoices("CORS_ORIGINS", "API_CORS_ORIGINS"),
    )
    cors_origin_regex: str = Field(
        default=r"http://(localhost|127\.0\.0\.1)(:\d+)?",
        validation_alias="CORS_ORIGIN_REGEX",
    )

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()