import os
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    PROJECT_NAME: str = os.getenv("PROJECT_NAME", "Real-Time Unified Shipment Tracking Platform")
    VERSION: str = os.getenv("VERSION", "1.0.0")
    API_V1_STR: str = "/api/v1"
    
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./shipping.db")
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    GOOGLE_MAPS_API_KEY: str = os.getenv("GOOGLE_MAPS_API_KEY", "")
    
    @property
    def SQLALCHEMY_DATABASE_URL(self) -> str:
        # Prioritize the environment variable (Supabase)
        return os.getenv("DATABASE_URL", self.DATABASE_URL)
    
    SECRET_KEY: str = os.getenv("SECRET_KEY", "secret")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30))
    # Enable fallback to a seeded admin user when no access token is provided.
    # This is useful during development but should be disabled in production.
    ALLOW_INSECURE_FALLBACK: bool = os.getenv("ALLOW_INSECURE_FALLBACK", "false").lower() in ["1", "true", "yes"]
    
    SMTP_SERVER: str = os.getenv("SMTP_SERVER", "")
    SMTP_PORT: int = int(os.getenv("SMTP_PORT", 587))
    SMTP_USER: str = os.getenv("SMTP_USER", "")
    SMTP_PASSWORD: str = os.getenv("SMTP_PASSWORD", "")

    # For mobile QR scanning, we need the local network IP and port
    MOBILE_SCAN_HOST: str = os.getenv("MOBILE_SCAN_HOST", "")
    MOBILE_SCAN_PORT: int = int(os.getenv("MOBILE_SCAN_PORT", 5173))

    # Supabase Configuration
    SUPABASE_URL: str = os.getenv("SUPABASE_URL", "")
    SUPABASE_SERVICE_ROLE_KEY: str = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")

    class Config:
        case_sensitive = True

settings = Settings()
