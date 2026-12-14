import os
import json
import logging

from pathlib import Path
from dotenv import load_dotenv

from src.exporter import JsonExporter, XmlExporter, Exporter
from src.cli import Cli
from src.loader import DataLoader
from src.database import PostgresDatabase
from src.reports import RoomReports
from src.schema import Schema

ROOT = Path(__file__).resolve().parent

EXPORTERS: dict[str, type[Exporter]] = {
    "json": JsonExporter,
    "xml": XmlExporter,
}

DB_ENV_VARS = ("DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD")

def read_json(file_path: str | Path) -> list[dict]:
    raw_data = Path(file_path).read_text(encoding="utf-8")
    return json.loads(raw_data)

def require_db_settings() -> dict[str, str]:
    settings: dict[str, str] = {}
    for name in DB_ENV_VARS:
        value = os.getenv(name)
        if not value:
            raise RuntimeError(f"Environment variable is not set: {name}")
        settings[name] = value
    return settings

def main() -> None:
    logging.basicConfig(level=logging.INFO)

    load_dotenv()

    logging.info("Starting the application")

    args = Cli().parse()

    room_records = read_json(args.rooms_path)
    student_records = read_json(args.students_path)

    db_settings = require_db_settings()
    database = PostgresDatabase(
        host=db_settings["DB_HOST"],
        port=db_settings["DB_PORT"],
        dbname=db_settings["DB_NAME"],
        user=db_settings["DB_USER"],
        password=db_settings["DB_PASSWORD"],
    )

    with database as db: 
        room_reports = RoomReports(db)
        loader = DataLoader(db)
        schema = Schema(db)

        schema.init_schema(ROOT / "sql" / "schema.sql")
        schema.drop_indexes(ROOT / "sql" / "drop_indexes.sql")
        loader.reload(room_records, student_records)
        schema.create_indexes(ROOT / "sql" / "indexes.sql")

        reports = room_reports.collect_all_reports()

    exporter_class = EXPORTERS[args.output_format]
    exporter = exporter_class()

    output_file = ROOT / "output" / f"report.{args.output_format}"
    exporter.export(reports, output_file)

    logging.info(f"Report exported to {output_file}")
    logging.info("Application finished")

       
if __name__ == "__main__":
     main()
