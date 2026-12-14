import os
from dotenv import load_dotenv

DB_ENV_VARS = ("DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD")

def require_db_settings() -> dict[str, str]:
    load_dotenv()
    settings: dict[str, str] = {}
    for name in DB_ENV_VARS:
        value = os.getenv(name)
        if not value:
            raise RuntimeError(f"Environment variable is not set: {name}")
        settings[name] = value
    return settings
