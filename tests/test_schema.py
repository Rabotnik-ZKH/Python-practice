from pathlib import Path

from tests.fakes import FakeDatabase
from src.schema import Schema

def test_init_schema_executes_the_given_script(tmp_path: Path) -> None:
    database = FakeDatabase()
    path = tmp_path / "schema.sql"

    Schema(database).init_schema(path)

    assert database.scripts == [path]

def test_drop_indexes_executes_the_given_script(tmp_path: Path) -> None:
    database = FakeDatabase()
    path = tmp_path / "drop_indexes.sql"

    Schema(database).drop_indexes(path)

    assert database.scripts == [path]

def test_create_indexes_executes_the_given_script(tmp_path: Path) -> None:
    database = FakeDatabase()
    path = tmp_path / "indexes.sql"

    Schema(database).create_indexes(path)

    assert database.scripts == [path]
