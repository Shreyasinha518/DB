import os
from pathlib import Path
from dotenv import load_dotenv
import reflex as rx

_env_path = Path(__file__).resolve().parent / "backend" / ".env"
if _env_path.exists():
    load_dotenv(dotenv_path=_env_path)
else:
    load_dotenv()

db_url = os.getenv("DATABASE_URL", "sqlite:///inventory.db")
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql://", 1)

config = rx.Config(
    app_name="frontend",
    db_url=db_url,
)


