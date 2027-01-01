"""Safety checks for the PostgreSQL backup wrapper."""
from pathlib import Path

import pytest

from scripts.backup_postgres_db import backup_database


def _runner(command, **_kwargs):
    if command[0] == "pg_dump":
        output = Path(command[command.index("--file") + 1])
        output.write_bytes(b"custom archive")
    return type("Result", (), {"returncode": 0, "stdout": b"", "stderr": b""})()


def test_backup_is_verified_and_keeps_existing_destination(tmp_path):
    destination = tmp_path / "history.dump"
    result = backup_database("postgresql+psycopg://user:secret@localhost:5432/koa", destination, _runner)
    assert result == destination.resolve()
    assert destination.read_bytes() == b"custom archive"
    with pytest.raises(FileExistsError):
        backup_database("postgresql+psycopg://user:secret@localhost:5432/koa", destination, _runner)


def test_backup_requires_postgresql(tmp_path):
    with pytest.raises(ValueError, match="PostgreSQL"):
        backup_database("sqlite:///history.sqlite3", tmp_path / "history.dump", _runner)


def test_failed_dump_removes_partial_files(tmp_path):
    destination = tmp_path / "history.dump"
    def failed_runner(_command, **_kwargs):
        return type("Result", (), {"returncode": 1, "stdout": b"", "stderr": b"failure"})()
    with pytest.raises(RuntimeError, match="pg_dump failed"):
        backup_database("postgresql://user:secret@localhost/koa", destination, failed_runner)
    assert not destination.exists()
    assert not (tmp_path / "history.dump.partial").exists()
