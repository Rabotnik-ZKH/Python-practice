from typing import Any
from src.database import Database

class DataLoader:
    def __init__(self, db: Database) -> None:
        self._db = db

    def reload(
        self,
        room_records: list[dict[str, Any]],
        student_records: list[dict[str, Any]],
    ) -> None:
        room_values = [(item["id"], item["name"]) for item in room_records]
        student_values = [
            (item["id"], item["name"], item["birthday"], item["sex"], item["room"])
            for item in student_records
        ]

        with self._db.transaction():
            self._db.execute("TRUNCATE TABLE students, rooms;")
            self._db.execute_bulk_insert(
                "INSERT INTO rooms (room_id, name) VALUES %s",
                room_values,
            )
            self._db.execute_bulk_insert(
                "INSERT INTO students (student_id, name, birthday, sex, room_id) VALUES %s",
                student_values,
            )
