from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "taxi-whatsapp"
    env: str = "dev"
    log_level: str = "INFO"
    api_base_url: str = "http://localhost:8000"

    database_url: str

    jwt_secret: str
    jwt_alg: str = "HS256"
    jwt_expires_min: int = 60 * 24 * 30

    admin_seed_phone: str | None = None
    admin_seed_password: str | None = None

    whatsapp_verify_token: str
    whatsapp_access_token: str
    whatsapp_phone_number_id: str
    whatsapp_graph_api_base: str = "https://graph.facebook.com/v20.0"

    map_provider: str = "mock"
    fare_base: float = 50
    fare_per_km: float = 18
    fare_per_min: float = 2


settings = Settings()
