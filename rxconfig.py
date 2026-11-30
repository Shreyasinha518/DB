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

# Public URL the browser uses to reach the backend. On Render, Caddy serves
# frontend + backend on the same origin, so this is the service's external URL.
api_url = (
    os.getenv("API_URL")
    or os.getenv("RENDER_EXTERNAL_URL")
    or "http://localhost:8000"
)

config = rx.Config(
    app_name="frontend",
    db_url=db_url,
    api_url=api_url,
    show_built_with_reflex=False,
)


