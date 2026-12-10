from pathlib import Path
from src.database import Database

class Schema:
    def __init__(self, db: Database) -> None:
        self._db = db

    def init_schema(self, schema_path: str | Path) -> None:
        self._db.execute_script(schema_path)
