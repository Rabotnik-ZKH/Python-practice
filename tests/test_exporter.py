import json
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

import pytest

from src.exporter import JsonExporter, XmlExporter, export_report

def test_serialize_default_converts_decimal_to_float() -> None:
    assert JsonExporter._serialize_default(Decimal("1.5")) == 1.5

def test_serialize_default_converts_other_values_to_string() -> None:
    assert JsonExporter._serialize_default(7) == "7"

def test_json_export_writes_indented_file_and_removes_temp(tmp_path: Path) -> None:
    data = {"rooms_with_students_count": [{"room_id": 1, "name": "Room"}]}
    path = tmp_path / "nested" / "report.json"

    JsonExporter().export(data, path)

    assert json.loads(path.read_text(encoding="utf-8")) == data
    assert "\n    " in path.read_text(encoding="utf-8")
    assert not path.with_suffix(".json.tmp").exists()

def test_json_export_writes_decimal_as_number(tmp_path: Path) -> None:
    path = tmp_path / "report.json"

    JsonExporter().export({"avg": Decimal("1.5")}, path)

    assert json.loads(path.read_text(encoding="utf-8")) == {"avg": 1.5}

def test_json_export_failure_keeps_existing_file(tmp_path: Path) -> None:
    path = tmp_path / "report.json"
    path.write_text("previous", encoding="utf-8")

    with patch("src.exporter.json.dump", side_effect=ValueError("dump failed")):
        with pytest.raises(ValueError, match="dump failed"):
            JsonExporter().export({"rooms": []}, path)

    assert path.read_text(encoding="utf-8") == "previous"
    assert not path.with_suffix(".json.tmp").exists()

def test_xml_export_writes_report_structure(tmp_path: Path) -> None:
    path = tmp_path / "report.xml"

    XmlExporter().export({"mixed_sex_rooms": [{"name": "Room #1"}]}, path)

    text = path.read_text(encoding="utf-8")
    assert "<report>" in text
    assert "<mixed_sex_rooms>" in text
    assert "<item>" in text
    assert "<name>Room #1</name>" in text
    assert not path.with_suffix(".xml.tmp").exists()

def test_xml_export_writes_empty_text_for_none(tmp_path: Path) -> None:
    path = tmp_path / "report.xml"

    XmlExporter().export({"rooms": [{"name": None}]}, path)

    assert "<name />" in path.read_text(encoding="utf-8") or "<name></name>" in path.read_text(encoding="utf-8")

def test_xml_export_failure_keeps_existing_file(tmp_path: Path) -> None:
    path = tmp_path / "report.xml"
    path.write_text("<old/>", encoding="utf-8")

    with patch("src.exporter.ET.ElementTree.write", side_effect=OSError("disk")):
        with pytest.raises(OSError, match="disk"):
            XmlExporter().export({"rooms": [{"name": "A"}]}, path)

    assert path.read_text(encoding="utf-8") == "<old/>"
    assert not path.with_suffix(".xml.tmp").exists()

def test_export_report_writes_json(tmp_path: Path) -> None:
    data = {"rooms": [{"room_id": 1}]}

    output = export_report(data, "json", tmp_path)

    assert output == tmp_path / "report.json"
    assert json.loads(output.read_text(encoding="utf-8")) == data

def test_export_report_writes_xml(tmp_path: Path) -> None:
    output = export_report({"rooms": [{"name": "A"}]}, "xml", tmp_path)

    assert output == tmp_path / "report.xml"
    assert "<name>A</name>" in output.read_text(encoding="utf-8")

def test_export_report_unknown_format() -> None:
    with pytest.raises(KeyError):
        export_report({}, "csv", Path("."))
