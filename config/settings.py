'''Application settings loaded from environment variables.'''
from dataclasses import dataclass
import os
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    app_name: str = "J.A.R.V.I.S."
    language: str = "fr-FR"
    database_path: str = os.getenv("JARVIS_DB_PATH", "jarvis_memory.sqlite3")
    enable_system_actions: bool = os.getenv("JARVIS_ENABLE_SYSTEM_ACTIONS", "false").lower() == "true"

settings = Settings()
