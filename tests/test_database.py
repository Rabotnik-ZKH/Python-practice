import logging
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from psycopg2.extras import RealDictCursor

from src.database import Database, PostgresDatabase

class RecordingDatabase(Database):
    def __init__(self) -> None:
        self.connected = False
        self.closed = False

    def connect(self) -> None:
        self.connected = True

    def close(self) -> None:
        self.closed = True

    def execute_script(self, filepath: str | Path) -> None:
        pass

    def execute(self, query: str) -> None:
        pass

    def execute_bulk_insert(self, query: str, values) -> None:
        pass

    def fetch_all(self, query: str) -> list[dict]:
        return []

    def transaction(self):
        raise NotImplementedError

def _connected() -> tuple[PostgresDatabase, MagicMock, MagicMock]:
    database = PostgresDatabase("localhost", "5432", "practice", "user", "secret")
    connection = MagicMock()
    connection.closed = 0
    cursor = MagicMock()
    connection.cursor.return_value.__enter__.return_value = cursor
    database._conn = connection
    return database, connection, cursor

def test_enter_connects_and_returns_self() -> None:
    database = RecordingDatabase()

    assert database.__enter__() is database
    assert database.connected is True

def test_exit_closes() -> None:
    database = RecordingDatabase()

    database.__exit__(None, None, None)

    assert database.closed is True

def test_connect_passes_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    connect = MagicMock()
    monkeypatch.setattr("src.database.psycopg2.connect", connect)
    database = PostgresDatabase("localhost", "5432", "practice", "user", "secret")

    database.connect()

    connect.assert_called_once_with(
        host="localhost",
        port="5432",
        dbname="practice",
        user="user",
        password="secret",
    )

def test_close_open_connection() -> None:
    database, connection, _cursor = _connected()

    database.close()

    connection.close.assert_called_once()

def test_close_without_connection() -> None:
    database = PostgresDatabase("localhost", "5432", "practice", "user", "secret")

    database.close()

def test_close_already_closed_connection() -> None:
    database, connection, _cursor = _connected()
    connection.closed = 1

    database.close()

    connection.close.assert_not_called()

def test_transaction_commits_on_success() -> None:
    database, connection, _cursor = _connected()

    with database.transaction():
        pass

    connection.commit.assert_called_once()
    connection.rollback.assert_not_called()

def test_transaction_rolls_back_on_error() -> None:
    database, connection, _cursor = _connected()

    with pytest.raises(RuntimeError, match="failed"):
        with database.transaction():
            raise RuntimeError("failed")

    connection.rollback.assert_called_once()
    connection.commit.assert_not_called()

def test_execute_script_runs_file_inside_transaction(tmp_path: Path) -> None:
    database, connection, cursor = _connected()
    path = tmp_path / "schema.sql"
    path.write_text("SELECT 1;", encoding="utf-8")

    database.execute_script(path)

    cursor.execute.assert_called_once_with("SELECT 1;")
    connection.commit.assert_called_once()

def test_execute_script_missing_file_does_not_start_transaction(tmp_path: Path) -> None:
    database, connection, _cursor = _connected()

    with pytest.raises(FileNotFoundError):
        database.execute_script(tmp_path / "missing.sql")

    connection.commit.assert_not_called()
    connection.cursor.assert_not_called()

def test_execute_sends_query() -> None:
    database, _connection, cursor = _connected()

    database.execute("TRUNCATE TABLE students;")

    cursor.execute.assert_called_once_with("TRUNCATE TABLE students;")

def test_execute_bulk_insert_skips_empty_values() -> None:
    database, connection, _cursor = _connected()

    database.execute_bulk_insert("INSERT INTO rooms (room_id, name) VALUES %s", [])

    connection.cursor.assert_not_called()

def test_execute_bulk_insert_sends_rows(monkeypatch: pytest.MonkeyPatch) -> None:
    database, _connection, cursor = _connected()
    execute_values = MagicMock()
    monkeypatch.setattr("src.database.execute_values", execute_values)
    rows = [(1, "Room #1")]

    database.execute_bulk_insert("INSERT INTO rooms (room_id, name) VALUES %s", rows)

    execute_values.assert_called_once_with(
        cursor,
        "INSERT INTO rooms (room_id, name) VALUES %s",
        rows,
    )

def test_fetch_all_returns_plain_dicts() -> None:
    database, connection, cursor = _connected()
    cursor.fetchall.return_value = [{"room_id": 1, "name": "A"}, {"room_id": 2, "name": "B"}]

    rows = database.fetch_all("SELECT room_id, name FROM rooms")

    assert rows == [{"room_id": 1, "name": "A"}, {"room_id": 2, "name": "B"}]
    assert all(type(row) is dict for row in rows)
    connection.cursor.assert_called_once_with(cursor_factory=RealDictCursor)

def test_fetch_all_logs_query_and_row_count(caplog: pytest.LogCaptureFixture) -> None:
    database, _connection, cursor = _connected()
    cursor.fetchall.return_value = [{"room_id": 1}, {"room_id": 2}]

    with caplog.at_level(logging.DEBUG):
        database.fetch_all("SELECT room_id FROM rooms")

    assert "SELECT room_id FROM rooms" in caplog.text
    assert "fetched 2 rows" in caplog.text
