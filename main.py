import logging

from pathlib import Path

from src.exporter import export_report
from src.cli import Cli
from src.loader import DataLoader
from src.database import PostgresDatabase
from src.reader import read_json
from src.reports import RoomReports
from src.schema import Schema
from src.settings import require_db_settings

ROOT = Path(__file__).resolve().parent

def main() -> None:
    args = Cli().parse()

    logging.basicConfig(level=logging.DEBUG if args.debug else logging.INFO)

    logging.info("Starting the application")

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

    output_file = export_report(reports, args.output_format, ROOT / "output")

    logging.info(f"Report exported to {output_file}")
    logging.info("Application finished")

       
if __name__ == "__main__":
     main()
