from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    environment: str = Field(default="development")
    engine_name: str = Field(default="quantloom-core")
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])

    # Optional BYOK market data & paper/live trading credentials
    alpaca_api_key: str = Field(default="")
    alpaca_api_secret: str = Field(default="")
    finnhub_api_key: str = Field(default="")
    kotak_neo_consumer_key: str = Field(default="")
    kotak_neo_access_token: str = Field(default="")
    binance_api_key: str = Field(default="")
    binance_api_secret: str = Field(default="")
    binance_testnet_api_key: str = Field(default="")
    binance_testnet_api_secret: str = Field(default="")

    # Security & Risk Guardrails
    master_encryption_key: str = Field(default="")
    quantloom_api_token: str = Field(default="")
    broker_api_rate_limit_per_min: int = Field(default=60)
    kill_switch_rate_limit_per_min: int = Field(default=30)
    public_ip_lookup_url: str = Field(default="https://api.ipify.org?format=json")

    # Paper & risk ledger storage (SQLite aiosqlite or PostgreSQL asyncpg)
    paper_database_url: str = Field(default="sqlite+aiosqlite:///./quantloom_paper.db")

    # Optional BYOK free-tier AI Strategist LLM settings (Mode A)
    gemini_api_key: str = Field(default="")
    openrouter_api_key: str = Field(default="")
    ollama_base_url: str = Field(default="http://localhost:11434")
    llm_model: str = Field(default="gemini-2.0-flash")


settings = Settings()
