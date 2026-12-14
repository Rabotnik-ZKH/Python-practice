from contextlib import contextmanager
from pathlib import Path
from typing import Any, Sequence

from src.database import Database

class FakeDatabase(Database):
    def __init__(self) -> None:
        self.connected = False
        self.closed = False
        self.executed: list[str] = []
        self.scripts: list[str | Path] = []
        self.bulk_inserts: list[tuple[str, Sequence[tuple[Any, ...]]]] = []
        self.fetch_calls: list[str] = []
        self.fetch_queue: list[list[dict[str, Any]]] = []
        self.fetch_result: list[dict[str, Any]] = []
        self.transaction_succeeded = 0
        self.transaction_failed = 0
        self.execute_error: Exception | None = None

    def connect(self) -> None:
        self.connected = True

    def close(self) -> None:
        self.closed = True

    def execute_script(self, filepath: str | Path) -> None:
        self.scripts.append(filepath)

    def execute(self, query: str) -> None:
        self.executed.append(query)
        if self.execute_error is not None:
            raise self.execute_error

    def execute_bulk_insert(self, query: str, values: Sequence[tuple[Any, ...]]) -> None:
        self.bulk_inserts.append((query, values))

    def fetch_all(self, query: str) -> list[dict[str, Any]]:
        self.fetch_calls.append(query)
        if self.fetch_queue:
            return self.fetch_queue.pop(0)
        return self.fetch_result

    @contextmanager
    def transaction(self):
        try:
            yield
        except Exception:
            self.transaction_failed += 1
            raise
        self.transaction_succeeded += 1
