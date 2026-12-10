from typing import Any
from src.database import Database

class RoomReports:
    def __init__(self, db: Database) -> None:
        self._db = db

    def get_rooms_with_students_count(self) -> list[dict[str, Any]]:
        query = """ SELECT
                        r.roomid,
                        r.name,
                        COUNT(s.studentid) AS students_count
                    FROM rooms r
                    LEFT JOIN students s ON r.roomid = s.room
                    GROUP BY r.roomid, r.name
                    ORDER BY r.roomid
                """
        return self._db.fetch_all(query)

    def get_top_5_smallest_rooms_by_avg_students_age(self) -> list[dict[str, Any]]:
        query = """ SELECT
                        r.roomId,
                        r.name,
                        ROUND(AVG(EXTRACT(YEAR FROM AGE(CURRENT_DATE, s.birthday)))::numeric, 2) AS avg_age
                    FROM rooms r
                    JOIN students s ON r.roomId = s.room
                    GROUP BY r.roomId, r.name
                    ORDER BY avg_age ASC
                    LIMIT 5;
                """
        return self._db.fetch_all(query)

    def get_top_5_largest_age_diff_rooms(self) -> list[dict[str, Any]]:
        query = """ SELECT
                        r.roomid,
                        r.name,
                        EXTRACT(YEAR FROM AGE(MAX(s.birthday), MIN(s.birthday))) AS age_diff
                    FROM rooms r
                    JOIN students s ON s.room = r.roomid
                    GROUP BY r.roomid, r.name
                    ORDER BY age_diff DESC, r.roomid
                    LIMIT 5
                """
        return self._db.fetch_all(query)

    def get_mixed_sex_rooms(self) -> list[dict[str, Any]]:
        query = """ SELECT r.roomId, r.name
                    FROM rooms r
                    JOIN students s ON r.roomId = s.room
                    GROUP BY r.roomId, r.name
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
