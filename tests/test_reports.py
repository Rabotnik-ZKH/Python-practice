from tests.fakes import FakeDatabase
from src.reports import RoomReports

def test_rooms_with_students_count_returns_fetch_rows_and_count_sql() -> None:
    database = FakeDatabase()
    database.fetch_result = [{"room_id": 1, "students_count": 3}]
    reports = RoomReports(database)

    rows = reports.get_rooms_with_students_count()

    assert rows == [{"room_id": 1, "students_count": 3}]
    assert "COUNT(s.student_id)" in database.fetch_calls[0]
    assert "LEFT JOIN" in database.fetch_calls[0]

def test_smallest_avg_age_returns_fetch_rows_and_limit_sql() -> None:
    database = FakeDatabase()
    database.fetch_result = [{"room_id": 4, "avg_age": 10}]
    reports = RoomReports(database)

    rows = reports.get_top_5_smallest_rooms_by_avg_students_age()

    assert rows == [{"room_id": 4, "avg_age": 10}]
    assert "AVG(CURRENT_DATE - s.birthday)" in database.fetch_calls[0]
    assert "/ 365.25" in database.fetch_calls[0]
    assert "AS avg_age" in database.fetch_calls[0]
    assert "LIMIT 5" in database.fetch_calls[0]

def test_largest_age_diff_returns_fetch_rows_and_limit_sql() -> None:
    database = FakeDatabase()
    database.fetch_result = [{"room_id": 8, "age_diff": 100}]
    reports = RoomReports(database)

    rows = reports.get_top_5_largest_age_diff_rooms()

    assert rows == [{"room_id": 8, "age_diff": 100}]
    assert "MAX(s.birthday) - MIN(s.birthday)" in database.fetch_calls[0]
    assert "/ 365.25" in database.fetch_calls[0]
    assert "AS age_diff" in database.fetch_calls[0]
    assert "LIMIT 5" in database.fetch_calls[0]

def test_mixed_sex_rooms_returns_fetch_rows_and_having_sql() -> None:
    database = FakeDatabase()
    database.fetch_result = [{"room_id": 2, "name": "Room #2"}]
    reports = RoomReports(database)

    rows = reports.get_mixed_sex_rooms()

    assert rows == [{"room_id": 2, "name": "Room #2"}]
    assert "COUNT(DISTINCT s.sex) > 1" in database.fetch_calls[0]

def test_collect_all_reports_uses_each_getter() -> None:
    database = FakeDatabase()
    count_rows = [{"room_id": 1}]
    avg_rows = [{"room_id": 2}]
    diff_rows = [{"room_id": 3}]
    mixed_rows = [{"room_id": 4}]
    database.fetch_queue = [count_rows, avg_rows, diff_rows, mixed_rows]

    result = RoomReports(database).collect_all_reports()

    assert result == {
        "rooms_with_students_count": count_rows,
        "top_5_smallest_avg_age_rooms": avg_rows,
        "top_5_largest_age_diff_rooms": diff_rows,
        "mixed_sex_rooms": mixed_rows,
    }
