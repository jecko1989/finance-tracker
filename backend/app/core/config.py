from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./finance_tracker.db"
    jwt_secret: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60 * 24
    admin_username: str = "admin"
    admin_password: str = "admin"
    # Origini CORS separate da virgola. Vuoto = nessuna: frontend e API stanno sullo stesso origine (nginx/proxy Vite).
    cors_origins: str = ""
    # "development" tollera i default di comodo (admin/admin); qualsiasi altro valore li rifiuta.
    environment: str = "development"


_PLACEHOLDER_PREFIXES = ("change-me", "genera-una", "cambiami")


def validate_security_settings(s: Settings) -> None:
    """Fuori da development rifiuta segreti di default o placeholder (JWT forgiabile, admin noto)."""
    if s.environment == "development":
        return
    problemi: list[str] = []
    if len(s.jwt_secret) < 32 or s.jwt_secret.lower().startswith(_PLACEHOLDER_PREFIXES):
        problemi.append("JWT_SECRET e' un placeholder o ha meno di 32 caratteri")
    pw = s.admin_password.lower()
    if len(pw) < 8 or pw in ("admin", "password") or pw.startswith(_PLACEHOLDER_PREFIXES):
        problemi.append("ADMIN_PASSWORD e' debole o un placeholder (minimo 8 caratteri)")
    if problemi:
        raise RuntimeError("Configurazione insicura: " + "; ".join(problemi) + ".")


@lru_cache
def get_settings() -> Settings:
    return Settings()
