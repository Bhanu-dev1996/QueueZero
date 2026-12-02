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
    whatsapp_access_token: str = Field(default="", validation_alias="WHATSAPP_ACCESS_TOKEN")
    whatsapp_phone_number_id: str = Field(
        default="", validation_alias="WHATSAPP_PHONE_NUMBER_ID"
    )
    whatsapp_api_version: str = Field(default="v21.0", validation_alias="WHATSAPP_API_VERSION")
    whatsapp_default_country_code: str = Field(
        default="91", validation_alias="WHATSAPP_DEFAULT_COUNTRY_CODE"
    )
    whatsapp_use_template: bool = Field(default=False, validation_alias="WHATSAPP_USE_TEMPLATE")
    whatsapp_template_name: str = Field(default="", validation_alias="WHATSAPP_TEMPLATE_NAME")
    whatsapp_template_language: str = Field(
        default="en", validation_alias="WHATSAPP_TEMPLATE_LANGUAGE"
    )
    sms_enabled: bool = Field(default=False, validation_alias="SMS_ENABLED")
    msg91_auth_key: str = Field(default="", validation_alias="MSG91_AUTH_KEY")
    msg91_sender_id: str = Field(default="QZERO", validation_alias="MSG91_SENDER_ID")
    msg91_route: str = Field(default="4", validation_alias="MSG91_ROUTE")
    owner_api_key: str = Field(default="", validation_alias="OWNER_API_KEY")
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