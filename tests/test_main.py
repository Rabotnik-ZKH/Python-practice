import logging
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from main import ROOT, main
from src.cli import CLIArgs

def _args(debug: bool) -> CLIArgs:
    return CLIArgs(
        students_path=Path("students.json"),
        rooms_path=Path("rooms.json"),
        output_format="json",
        debug=debug,
    )

def _run(monkeypatch: pytest.MonkeyPatch, debug: bool) -> tuple[list, MagicMock]:
    args = _args(debug)
    order: list = []
    basic_config = MagicMock()

    class FakeConnection:
        def __enter__(self):
            order.append("enter")
            return self

        def __exit__(self, exc_type, exc, traceback):
            order.append("exit")

    def parse(self):
        order.append("parse")
        return args

    def read_json(path):
        order.append(("read", path))
        return [{"id": 1}]

    def require_db_settings():
        order.append("settings")
        return {
            "DB_HOST": "localhost",
            "DB_PORT": "5432",
            "DB_NAME": "practice",
            "DB_USER": "user",
            "DB_PASSWORD": "secret",
        }

    def database(**kwargs):
        order.append(("database", kwargs))
        return FakeConnection()

    class FakeSchema:
        def __init__(self, db):
            self._db = db

        def init_schema(self, path):
            order.append(("init", path, self._db))

        def drop_indexes(self, path):
            order.append(("drop", path))

        def create_indexes(self, path):
            order.append(("create", path))

    class FakeLoader:
        def __init__(self, db):
            self._db = db

        def reload(self, rooms, students):
            order.append(("reload", rooms, students, self._db))

    class FakeReports:
        def __init__(self, db):
            self._db = db

        def collect_all_reports(self):
            order.append(("collect", self._db))
            return {"rooms_with_students_count": [{"room_id": 1}]}

    def export_report(data, output_format, output_dir):
        order.append(("export", data, output_format, output_dir))
        return output_dir / f"report.{output_format}"

    monkeypatch.setattr("main.Cli.parse", parse)
    monkeypatch.setattr("main.read_json", read_json)
    monkeypatch.setattr("main.require_db_settings", require_db_settings)
    monkeypatch.setattr("main.PostgresDatabase", database)
    monkeypatch.setattr("main.Schema", FakeSchema)
    monkeypatch.setattr("main.DataLoader", FakeLoader)
    monkeypatch.setattr("main.RoomReports", FakeReports)
    monkeypatch.setattr("main.export_report", export_report)
    monkeypatch.setattr("main.logging.basicConfig", basic_config)
    monkeypatch.setattr("main.logging.info", lambda *args, **kwargs: None)

    main()
    return order, basic_config

def test_main_defaults_to_info_logging(monkeypatch: pytest.MonkeyPatch) -> None:
    _order, basic_config = _run(monkeypatch, debug=False)

    basic_config.assert_called_once_with(level=logging.INFO)

def test_main_debug_flag_sets_debug_logging(monkeypatch: pytest.MonkeyPatch) -> None:
    _order, basic_config = _run(monkeypatch, debug=True)

    basic_config.assert_called_once_with(level=logging.DEBUG)

def test_main_runs_steps_in_order_inside_the_connection(monkeypatch: pytest.MonkeyPatch) -> None:
    order, _basic_config = _run(monkeypatch, debug=False)
    reports = {"rooms_with_students_count": [{"room_id": 1}]}

    assert [step if not isinstance(step, tuple) else step[0] for step in order] == [
        "parse",
        "read",
        "read",
        "settings",
        "database",
        "enter",
        "init",
        "drop",
        "reload",
        "create",
        "collect",
        "exit",
        "export",
    ]
    assert order[1] == ("read", Path("rooms.json"))
    assert order[2] == ("read", Path("students.json"))
    assert order[4] == ("database", {
        "host": "localhost",
        "port": "5432",
        "dbname": "practice",
        "user": "user",
        "password": "secret",
    })
    connection = order[6][2]
    assert order[8][3] is connection
    assert order[10][1] is connection
    assert order[6][1] == ROOT / "sql" / "schema.sql"
    assert order[7] == ("drop", ROOT / "sql" / "drop_indexes.sql")
    assert order[8][1] == [{"id": 1}]
    assert order[8][2] == [{"id": 1}]
    assert order[9] == ("create", ROOT / "sql" / "indexes.sql")
    assert order[12] == ("export", reports, "json", ROOT / "output")
