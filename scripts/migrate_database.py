"""Apply pending Alembic migrations to the configured PostgreSQL database."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from database import database


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
    database.apply_migrations()
    for migration in database.migration_status():
        print(f"Current Alembic revision: {migration['version']}")
