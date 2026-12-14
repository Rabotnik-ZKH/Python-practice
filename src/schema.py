from pathlib import Path
from src.database import Database

class Schema:
    def __init__(self, db: Database) -> None:
        self._db = db

    def init_schema(self, schema_path: str | Path) -> None:
        self._db.execute_script(schema_path)

    def drop_indexes(self, drop_indexes_path: str | Path) -> None:
        self._db.execute_script(drop_indexes_path)

    def create_indexes(self, indexes_path: str | Path) -> None:
        self._db.execute_script(indexes_path)
