import re
import sys
from pathlib import Path

import pytest

from src.cli import Cli

def _write_inputs(tmp_path: Path) -> tuple[Path, Path]:
    students = tmp_path / "students.json"
    rooms = tmp_path / "rooms.json"
    students.write_text("[]", encoding="utf-8")
    rooms.write_text("[]", encoding="utf-8")
    return students, rooms

def test_parse_json_without_debug(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    students, rooms = _write_inputs(tmp_path)
    monkeypatch.setattr(
        sys,
        "argv",
        ["main.py", "-s", str(students), "-r", str(rooms), "-f", "json"],
    )

    args = Cli().parse()

    assert args.students_path == students
    assert args.rooms_path == rooms
    assert args.output_format == "json"
    assert args.debug is False

def test_parse_upper_case_format(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    students, rooms = _write_inputs(tmp_path)
    monkeypatch.setattr(
        sys,
        "argv",
        ["main.py", "-s", str(students), "-r", str(rooms), "--format", "XML"],
    )

    assert Cli().parse().output_format == "xml"

def test_parse_debug_flag(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    students, rooms = _write_inputs(tmp_path)
    monkeypatch.setattr(
        sys,
        "argv",
        ["main.py", "-s", str(students), "-r", str(rooms), "-f", "json", "--debug"],
    )

    assert Cli().parse().debug is True

def test_parse_unknown_format_exits(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    students, rooms = _write_inputs(tmp_path)
    monkeypatch.setattr(
        sys,
        "argv",
        ["main.py", "-s", str(students), "-r", str(rooms), "-f", "csv"],
    )

    with pytest.raises(SystemExit):
        Cli().parse()

def test_parse_missing_required_argument_exits(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    students, _rooms = _write_inputs(tmp_path)
    monkeypatch.setattr(sys, "argv", ["main.py", "-s", str(students), "-f", "json"])

    with pytest.raises(SystemExit):
        Cli().parse()

def test_validate_files_accepts_existing_files(tmp_path: Path) -> None:
    students, rooms = _write_inputs(tmp_path)

    assert Cli._validate_files(students, rooms) is None

def test_validate_files_missing_path(tmp_path: Path) -> None:
    students, _rooms = _write_inputs(tmp_path)
    missing = tmp_path / "missing.json"

    with pytest.raises(FileNotFoundError, match=re.escape(str(missing))):
        Cli._validate_files(students, missing)
