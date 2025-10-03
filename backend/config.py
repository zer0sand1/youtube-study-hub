from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    google_client_id: str
    google_client_secret: str
    database_url: str
    jwt_secret_key: str
    jwt_algorithm: str

    class Config:
        env_file = ".env"


settings = Settings()
