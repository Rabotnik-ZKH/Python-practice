import json
import re
from pathlib import Path

import pytest

from src.reader import read_json

def test_read_json_returns_parsed_list(tmp_path: Path) -> None:
    path = tmp_path / "rooms.json"
    records = [{"id": 1, "name": "Room #1"}]
    path.write_text(json.dumps(records), encoding="utf-8")

    assert read_json(path) == records

def test_read_json_invalid_json_includes_path(tmp_path: Path) -> None:
    path = tmp_path / "rooms.json"
    path.write_text("{", encoding="utf-8")

    with pytest.raises(json.JSONDecodeError, match=re.escape(str(path))):
        read_json(path)

def test_read_json_missing_file_raises(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        read_json(tmp_path / "missing.json")
