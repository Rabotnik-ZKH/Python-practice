from typing import Any
from src.database import Database

class RoomReports:
    def __init__(self, db: Database) -> None:
        self._db = db

    def get_rooms_with_students_count(self) -> list[dict[str, Any]]:
        query = """ SELECT
                        r.room_id,
                        r.name,
                        COUNT(s.student_id) AS students_count
                    FROM rooms r
                    LEFT JOIN students s ON r.room_id = s.room_id
                    GROUP BY r.room_id, r.name
                    ORDER BY r.room_id
                """
        return self._db.fetch_all(query)

    def get_top_5_smallest_rooms_by_avg_students_age(self) -> list[dict[str, Any]]:
        query = """ SELECT
                        r.room_id,
                        r.name,
                        ROUND((AVG(CURRENT_DATE - s.birthday) / 365.25)::numeric, 2) AS avg_age
                    FROM rooms r
                    JOIN students s ON r.room_id = s.room_id
                    GROUP BY r.room_id, r.name
                    ORDER BY AVG(CURRENT_DATE - s.birthday) ASC
                    LIMIT 5;
                """
        return self._db.fetch_all(query)

    def get_top_5_largest_age_diff_rooms(self) -> list[dict[str, Any]]:
        query = """ SELECT
                        r.room_id,
                        r.name,
                        ROUND(((MAX(s.birthday) - MIN(s.birthday)) / 365.25)::numeric, 2) AS age_diff
                    FROM rooms r
                    JOIN students s ON r.room_id = s.room_id
                    GROUP BY r.room_id, r.name
                    ORDER BY (MAX(s.birthday) - MIN(s.birthday)) DESC
                    LIMIT 5;
                """
        return self._db.fetch_all(query)

    def get_mixed_sex_rooms(self) -> list[dict[str, Any]]:
        query = """ SELECT r.room_id, r.name
                    FROM rooms r
                    JOIN students s ON r.room_id = s.room_id
                    GROUP BY r.room_id, r.name
                    HAVING COUNT(DISTINCT s.sex) > 1
                """
        return self._db.fetch_all(query)

    def collect_all_reports(self) -> dict[str, list[dict[str, Any]]]:
        return {
            "rooms_with_students_count": self.get_rooms_with_students_count(),
            "top_5_smallest_avg_age_rooms": self.get_top_5_smallest_rooms_by_avg_students_age(),
            "top_5_largest_age_diff_rooms": self.get_top_5_largest_age_diff_rooms(),
            "mixed_sex_rooms": self.get_mixed_sex_rooms(),
        }
