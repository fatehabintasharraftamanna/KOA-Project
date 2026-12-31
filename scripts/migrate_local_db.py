"""Apply pending local SQLite schema migrations."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from database.database import apply_migrations, migration_status


if __name__ == "__main__":
    try:
        from dotenv import load_dotenv
        load_dotenv(ROOT / ".env")
    except ImportError:
        pass
    apply_migrations()
    for migration in migration_status():
        print(f"{migration['version']:03d} {migration['migration_name']} ({migration['applied_at']})")
