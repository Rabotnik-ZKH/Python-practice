import json
import xml.etree.ElementTree as ET

from abc import ABC, abstractmethod
from decimal import Decimal
from pathlib import Path
from typing import Any


class Exporter(ABC):
    
    @abstractmethod
    def export(self, data: dict[str, list[dict[str, Any]]], output_path: str | Path) -> None:
        pass

class JsonExporter(Exporter):
    @staticmethod
    def _serialize_default(obj: Any) -> float | str:
        if isinstance(obj, Decimal):
            return float(obj)
        return str(obj)

    def export(self, data: dict[str, list[dict[str, Any]]], output_path: str | Path) -> None:
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(path.suffix + ".tmp")

        try:
            with temporary.open("w", encoding="utf-8") as file:
                json.dump(
                    data,
                    file,
                    indent=4,
                    ensure_ascii=False,
                    default=self._serialize_default,
                )
            temporary.replace(path)
        except Exception:
            temporary.unlink(missing_ok=True)
            raise

class XmlExporter(Exporter):
    def export(self, data: dict[str, list[dict[str, Any]]], output_path: str | Path) -> None:
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(path.suffix + ".tmp")

        root = ET.Element("report")

        for section_name, rows in data.items():
            section = ET.SubElement(root, section_name)
            for row in rows:
                item_element = ET.SubElement(section, "item")
                for key, value in row.items():
                    field_element = ET.SubElement(item_element, key)
                    field_element.text = "" if value is None else str(value)

        ET.indent(root, space="  ")

        tree = ET.ElementTree(root)
        try:
            tree.write(temporary, encoding="utf-8", xml_declaration=True)
            temporary.replace(path)
        except Exception:
            temporary.unlink(missing_ok=True)
            raise

EXPORTERS: dict[str, type[Exporter]] = {
    "json": JsonExporter,
    "xml": XmlExporter,
}

def export_report(
    data: dict[str, list[dict[str, Any]]],
    output_format: str,
    output_dir: str | Path,
) -> Path:
    exporter = EXPORTERS[output_format]()
    output_file = Path(output_dir) / f"report.{output_format}"
    exporter.export(data, output_file)
    return output_file
