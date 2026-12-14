from tests.fakes import FakeDatabase
from src.loader import DataLoader

def test_reload_maps_records_inside_one_transaction() -> None:
    database = FakeDatabase()
    rooms = [{"id": 1, "name": "Room #1"}]
    students = [{
        "id": 2,
        "name": "Ann",
        "birthday": "2000-01-01",
        "sex": "F",
        "room": 1,
    }]

    DataLoader(database).reload(rooms, students)

    assert database.transaction_succeeded == 1
    assert database.transaction_failed == 0
    assert database.executed == ["TRUNCATE TABLE students, rooms;"]
    assert database.bulk_inserts == [
        ("INSERT INTO rooms (room_id, name) VALUES %s", [(1, "Room #1")]),
        (
            "INSERT INTO students (student_id, name, birthday, sex, room_id) VALUES %s",
            [(2, "Ann", "2000-01-01", "F", 1)],
        ),
    ]

def test_reload_empty_inputs_still_truncates_and_inserts() -> None:
    database = FakeDatabase()

    DataLoader(database).reload([], [])

    assert database.executed == ["TRUNCATE TABLE students, rooms;"]
    assert database.bulk_inserts == [
        ("INSERT INTO rooms (room_id, name) VALUES %s", []),
        ("INSERT INTO students (student_id, name, birthday, sex, room_id) VALUES %s", []),
    ]

def test_reload_execute_error_fails_the_transaction() -> None:
    database = FakeDatabase()
    database.execute_error = RuntimeError("truncate failed")

    try:
        DataLoader(database).reload([], [])
    except RuntimeError as error:
        assert str(error) == "truncate failed"
    else:
        raise AssertionError("reload should raise")

    assert database.transaction_failed == 1
    assert database.transaction_succeeded == 0
