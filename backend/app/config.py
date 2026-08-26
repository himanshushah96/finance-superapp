import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # --- Database ---
    # For SQL Server (production):
    #   DATABASE_URL=mssql+pyodbc://sa:YourStrong!Passw0rd@sqlserver:1433/financedb?driver=ODBC+Driver+17+for+SQL+Server&TrustServerCertificate=yes
    # For local dev without SQL Server installed, SQLite is used automatically as a fallback.
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "sqlite:///./financedb.sqlite3",
    )

    # --- Auth ---
    SECRET_KEY: str = os.getenv("SECRET_KEY", "CHANGE_ME_super_secret_key_please_rotate")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

    # --- CORS ---
    # Stored as a plain comma-separated string, not list[str]: pydantic-settings
    # tries to JSON-decode any env var mapped to a list-typed field, which fails
    # for a simple comma-separated value like "http://a,http://b" (not valid JSON).
    # Parsed into an actual list via the CORS_ORIGINS property below.
    CORS_ORIGINS_RAW: str = os.getenv(
        "CORS_ORIGINS", "http://localhost,http://localhost:5173,http://localhost:80"
    )

    @property
    def CORS_ORIGINS(self) -> list[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS_RAW.split(",") if origin.strip()]

    # --- Market data ---
    # Base currency used for portfolio totals when converting non-native-currency assets.
    BASE_CURRENCY: str = os.getenv("BASE_CURRENCY", "USD")
    PRICE_CACHE_TTL_SECONDS: int = int(os.getenv("PRICE_CACHE_TTL_SECONDS", "300"))

    class Config:
        env_file = ".env"


settings = Settings()
