"""Import existing private SQLite history into the configured PostgreSQL database."""
import argparse
from datetime import datetime
import json
from pathlib import Path
import sqlite3
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from database import database
from database.models import AnalysisBatch, Prediction

DEFAULT_SOURCE = ROOT / "instance" / "koa_history.sqlite3"


def migrate_history(source):
    """Copy all history rows in one PostgreSQL transaction; refuse duplicate batches."""
    source = Path(source).expanduser().resolve()
    if not source.is_file():
        raise FileNotFoundError(f"SQLite history file does not exist: {source}")
    uri = source.as_uri() + "?mode=ro"
    with sqlite3.connect(uri, uri=True) as sqlite_db:
        sqlite_db.row_factory = sqlite3.Row
        batches = sqlite_db.execute(
            "SELECT b.id, b.owner_username, b.status, b.expected_count, b.failure_count, "
            "b.started_at, b.finished_at, m.model_name, m.version_label "
            "FROM analysis_batches b JOIN model_versions m ON m.id=b.model_version_id "
            "ORDER BY b.started_at, b.id"
        ).fetchall()
        predictions = sqlite_db.execute(
            "SELECT batch_id, item_index, predicted_grade, probabilities_json, "
            "oa_probability, inverted, created_at FROM predictions ORDER BY batch_id, item_index"
        ).fetchall()

    prediction_rows = {}
    for item in predictions:
        prediction_rows.setdefault(item["batch_id"], []).append(item)

    with database.db_session() as session:
        existing = session.query(AnalysisBatch.id).filter(
            AnalysisBatch.id.in_([item["id"] for item in batches])
        ).all() if batches else []
        if existing:
            raise ValueError("At least one SQLite batch ID already exists in PostgreSQL; no rows were imported.")
        for item in batches:
            batch = AnalysisBatch(
                id=item["id"], owner_username=item["owner_username"],
                status=item["status"], expected_count=item["expected_count"],
                failure_count=item["failure_count"], model_name=item["model_name"],
                version_label=item["version_label"],
                started_at=datetime.fromisoformat(item["started_at"]),
                finished_at=datetime.fromisoformat(item["finished_at"]) if item["finished_at"] else None,
            )
            batch.predictions = [Prediction(
                item_index=row["item_index"], predicted_grade=row["predicted_grade"],
                probabilities=json.loads(row["probabilities_json"]),
                oa_probability=row["oa_probability"], inverted=bool(row["inverted"]),
                created_at=datetime.fromisoformat(row["created_at"]),
            ) for row in prediction_rows.get(item["id"], [])]
            session.add(batch)
    return len(batches), len(predictions)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE, help="Private SQLite history file to read.")
    args = parser.parse_args(argv)
    try:
        database.apply_migrations()
        batch_count, prediction_count = migrate_history(args.source)
    except (OSError, sqlite3.Error, ValueError) as exc:
        print(f"History import failed: {exc}", file=sys.stderr)
        return 1
    print(f"Imported {batch_count} batches and {prediction_count} prediction summaries.")
    print("The SQLite source was opened read-only and was not modified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
