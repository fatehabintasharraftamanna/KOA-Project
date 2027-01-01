"""Create and verify a private PostgreSQL custom-format backup with pg_dump."""
from datetime import datetime, timezone
import argparse
import os
from pathlib import Path
import subprocess
import sys

from dotenv import load_dotenv
from sqlalchemy.engine import make_url

ROOT = Path(__file__).resolve().parents[1]
BACKUP_DIR = ROOT / "db-backups"
DEFAULT_URL = "postgresql+psycopg://koa:koa-dev@127.0.0.1:5432/koa_history"
load_dotenv(ROOT / ".env")


def backup_database(database_url, destination, runner=subprocess.run):
    """Dump to an exclusive destination and verify archive readability."""
    destination = Path(destination).expanduser().resolve()
    if destination.exists():
        raise FileExistsError(f"Backup already exists; choose a new filename: {destination}")
    url = make_url(database_url)
    if url.get_backend_name() != "postgresql":
        raise ValueError("DATABASE_URL must point to PostgreSQL")
    destination.parent.mkdir(parents=True, exist_ok=True)
    descriptor = os.open(destination, os.O_CREAT | os.O_EXCL | os.O_RDWR, 0o600)
    os.close(descriptor)
    temporary = destination.with_name(destination.name + ".partial")
    environment = os.environ.copy()
    environment.update({
        "PGHOST": url.host or "localhost",
        "PGPORT": str(url.port or 5432),
        "PGDATABASE": url.database or "",
        "PGUSER": url.username or "",
        "PGSSLMODE": "require" if url.query.get("sslmode") == "require" else url.query.get("sslmode", "prefer"),
    })
    if url.password is not None:
        environment["PGPASSWORD"] = url.password
    try:
        dump = runner(
            ["pg_dump", "--format=custom", "--no-owner", "--file", str(temporary)],
            env=environment, capture_output=True, check=False,
        )
        if dump.returncode != 0:
            raise RuntimeError("pg_dump failed; confirm PostgreSQL client tools and database access.")
        if not temporary.is_file() or temporary.stat().st_size == 0:
            raise RuntimeError("pg_dump did not create a non-empty archive.")
        verify = runner(["pg_restore", "--list", str(temporary)], env=environment,
                        capture_output=True, check=False)
        if verify.returncode != 0:
            raise RuntimeError("PostgreSQL backup archive verification failed.")
        os.replace(temporary, destination)
    except Exception:
        temporary.unlink(missing_ok=True)
        destination.unlink(missing_ok=True)
        raise
    return destination


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--filename", help="Optional simple filename ending in .dump inside db-backups/.")
    args = parser.parse_args(argv)
    if args.filename:
        name = Path(args.filename)
        if name.name != args.filename or name.suffix.lower() != ".dump":
            parser.error("--filename must be a simple .dump filename, without a directory.")
        filename = args.filename
    else:
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        filename = f"koa_history_{timestamp}.dump"
    database_url = os.environ.get("DATABASE_URL", DEFAULT_URL)
    try:
        result = backup_database(database_url, BACKUP_DIR / filename)
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"Backup failed: {exc}", file=sys.stderr)
        return 1
    print(f"PostgreSQL backup created and archive-checked: {result}")
    print("Store this file on protected storage; it contains private prediction summaries.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
