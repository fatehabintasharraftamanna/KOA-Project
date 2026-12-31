"""Private local SQLite history store with forward-only SQL migrations."""
from datetime import datetime, timezone
from contextlib import contextmanager
import json
import math
import os
from pathlib import Path
import sqlite3
from uuid import uuid4


ROOT = Path(__file__).resolve().parents[1]
MIGRATIONS = ROOT / "migrations"
DEFAULT_PATH = ROOT / "instance" / "koa_history.sqlite3"


def database_path():
    configured = os.environ.get("KOA_DATABASE_PATH")
    return Path(configured).expanduser() if configured else DEFAULT_PATH


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def connect():
    path = database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA busy_timeout = 10000")
    return connection


@contextmanager
def db_session():
    connection = connect()
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def apply_migrations():
    with db_session() as connection:
        connection.execute(
            "CREATE TABLE IF NOT EXISTS schema_migrations ("
            "version INTEGER PRIMARY KEY, migration_name TEXT NOT NULL, applied_at TEXT NOT NULL)"
        )
        applied = {
            row["version"] for row in connection.execute("SELECT version FROM schema_migrations")
        }
        for path in sorted(MIGRATIONS.glob("[0-9][0-9][0-9]_*.sql")):
            version = int(path.name.split("_", 1)[0])
            if version in applied:
                continue
            connection.executescript("BEGIN IMMEDIATE;\n" + path.read_text(encoding="utf-8"))
            connection.execute(
                "INSERT INTO schema_migrations(version, migration_name, applied_at) VALUES (?, ?, ?)",
                (version, path.name, _now()),
            )


def migration_status():
    with db_session() as connection:
        exists = connection.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='schema_migrations'"
        ).fetchone()
        if not exists:
            return []
        return [dict(row) for row in connection.execute(
            "SELECT version, migration_name, applied_at FROM schema_migrations ORDER BY version"
        )]


def create_batch(owner_username, expected_count, model_name, version_label):
    if isinstance(expected_count, bool) or not isinstance(expected_count, int) or not 1 <= expected_count <= 10:
        raise ValueError("expected_count must be an integer from 1 to 10")
    batch_id = str(uuid4())
    now = _now()
    with db_session() as connection:
        connection.execute(
            "INSERT INTO model_versions(model_name, version_label, created_at) VALUES (?, ?, ?) "
            "ON CONFLICT(model_name, version_label) DO NOTHING",
            (model_name, version_label, now),
        )
        model = connection.execute(
            "SELECT id FROM model_versions WHERE model_name=? AND version_label=?",
            (model_name, version_label),
        ).fetchone()
        connection.execute(
            "INSERT INTO analysis_batches(id, owner_username, model_version_id, expected_count, started_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (batch_id, owner_username, model["id"], expected_count, now),
        )
    return batch_id


def batch_is_running(batch_id, owner_username):
    with db_session() as connection:
        row = connection.execute(
            "SELECT 1 FROM analysis_batches WHERE id=? AND owner_username=? AND status='running'",
            (batch_id, owner_username),
        ).fetchone()
    return row is not None


def save_prediction(batch_id, item_index, result):
    probabilities = result.get("probs")
    if not isinstance(probabilities, list) or len(probabilities) != 5:
        raise ValueError("A prediction must contain five class probabilities")
    if any(not isinstance(value, (int, float)) or not math.isfinite(value) or not 0 <= value <= 1
           for value in probabilities):
        raise ValueError("Class probabilities must be finite values between zero and one")
    if isinstance(item_index, bool) or not isinstance(item_index, int) or not 1 <= item_index <= 10:
        raise ValueError("item_index must be an integer from 1 to 10")
    grade = result.get("grade")
    oa_probability = result.get("oa_probability")
    if isinstance(grade, bool) or not isinstance(grade, int) or not 0 <= grade <= 4:
        raise ValueError("predicted grade must be from 0 to 4")
    if (not isinstance(oa_probability, (int, float)) or not math.isfinite(oa_probability)
            or not 0 <= oa_probability <= 1):
        raise ValueError("OA probability must be between zero and one")
    with db_session() as connection:
        batch = connection.execute(
            "SELECT expected_count, status FROM analysis_batches WHERE id=?", (batch_id,)
        ).fetchone()
        if batch is None or batch["status"] != "running" or item_index > batch["expected_count"]:
            raise ValueError("batch is unavailable or item index is outside the batch")
        connection.execute(
            "INSERT INTO predictions(batch_id, item_index, predicted_grade, probabilities_json, "
            "oa_probability, inverted, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (batch_id, item_index, grade, json.dumps(probabilities, separators=(",", ":")),
             float(oa_probability), int(bool(result.get("inverted"))), _now()),
        )


def complete_batch(batch_id, owner_username, failure_count):
    if isinstance(failure_count, bool) or not isinstance(failure_count, int) or failure_count < 0:
        raise ValueError("failure_count must be a non-negative integer")
    with db_session() as connection:
        batch = connection.execute(
            "SELECT expected_count FROM analysis_batches WHERE id=? AND owner_username=? AND status='running'",
            (batch_id, owner_username),
        ).fetchone()
        if batch is None:
            return False
        succeeded = connection.execute(
            "SELECT COUNT(*) FROM predictions WHERE batch_id=?", (batch_id,)
        ).fetchone()[0]
        if succeeded + failure_count != batch["expected_count"]:
            raise ValueError("success and failure counts must match the requested batch size")
        status = "completed" if failure_count == 0 else "partial" if succeeded else "failed"
        connection.execute(
            "UPDATE analysis_batches SET status=?, failure_count=?, finished_at=? WHERE id=?",
            (status, failure_count, _now(), batch_id),
        )
    return status


def list_history(owner_username, limit=20):
    limit = max(1, min(int(limit), 100))
    with db_session() as connection:
        batches = connection.execute(
            "SELECT b.id, b.status, b.expected_count, b.failure_count, b.started_at, b.finished_at, "
            "m.model_name, m.version_label, COUNT(p.id) AS succeeded "
            "FROM analysis_batches b JOIN model_versions m ON m.id=b.model_version_id "
            "LEFT JOIN predictions p ON p.batch_id=b.id WHERE b.owner_username=? "
            "GROUP BY b.id ORDER BY b.started_at DESC LIMIT ?",
            (owner_username, limit),
        ).fetchall()
        result = []
        for batch in batches:
            item = dict(batch)
            item["predictions"] = [
                {**dict(row), "probabilities": json.loads(row["probabilities_json"])}
                for row in connection.execute(
                    "SELECT item_index, predicted_grade, probabilities_json, oa_probability, inverted, created_at "
                    "FROM predictions WHERE batch_id=? ORDER BY item_index",
                    (item["id"],),
                )
            ]
            for prediction in item["predictions"]:
                prediction.pop("probabilities_json")
            result.append(item)
    return result


def history_summary(owner_username):
    with db_session() as connection:
        totals = connection.execute(
            "SELECT COUNT(p.id) AS prediction_count, AVG(p.oa_probability) AS mean_oa_probability "
            "FROM analysis_batches b LEFT JOIN predictions p ON p.batch_id=b.id "
            "WHERE b.owner_username=?",
            (owner_username,),
        ).fetchone()
        grades = connection.execute(
            "SELECT p.predicted_grade, COUNT(*) AS count FROM analysis_batches b "
            "JOIN predictions p ON p.batch_id=b.id WHERE b.owner_username=? "
            "GROUP BY p.predicted_grade ORDER BY p.predicted_grade",
            (owner_username,),
        ).fetchall()
    return {
        "prediction_count": totals["prediction_count"],
        "mean_oa_probability": totals["mean_oa_probability"],
        "grade_counts": {str(grade): 0 for grade in range(5)} | {
            str(row["predicted_grade"]): row["count"] for row in grades
        },
    }


def delete_batch(batch_id, owner_username):
    with db_session() as connection:
        cursor = connection.execute(
            "DELETE FROM analysis_batches WHERE id=? AND owner_username=?", (batch_id, owner_username)
        )
    return cursor.rowcount == 1
