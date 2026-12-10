import psycopg2
import logging

from abc import ABC, abstractmethod
from contextlib import AbstractContextManager, contextmanager
from pathlib import Path
from typing import Any, Sequence
from psycopg2.extras import RealDictCursor, execute_values

class Database(ABC):
    @abstractmethod
    def connect(self) -> None:
        pass

    @abstractmethod
    def close(self) -> None:
        pass

    @abstractmethod
    def execute_script(self, filepath: str | Path) -> None:
        pass

    @abstractmethod
    def execute(self, query: str) -> None:
        pass

    @abstractmethod
    def execute_bulk_insert(self, query: str, values: Sequence[tuple[Any, ...]]) -> None:
        pass

    @abstractmethod
    def fetch_all(self, query: str) -> list[dict[str, Any]]:
        pass

    @abstractmethod
    def transaction(self) -> AbstractContextManager[None]:
        pass

    def __enter__(self) -> "Database":
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.close()

class PostgresDatabase(Database):
    def __init__(self, host: str, port: str, dbname: str, user: str, password: str) -> None:
        self._config = {
            "host": host,
            "port": port,
            "dbname": dbname,
            "user": user,
            "password": password,
        }
        self._conn = None

    def connect(self) -> None:
        self._conn = psycopg2.connect(**self._config)

    def close(self) -> None:
        if self._conn and not self._conn.closed:
            self._conn.close()

    @contextmanager
    def transaction(self):
        try:
            yield
            self._conn.commit()
        except Exception:
            self._conn.rollback()
            raise

    def execute_script(self, filepath: str | Path) -> None:
        sql_script = Path(filepath).read_text(encoding="utf-8")
        try:
            with self._conn.cursor() as cur:
                cur.execute(sql_script)
            self._conn.commit()
        except Exception:
            self._conn.rollback()
            raise

    def execute(self, query: str) -> None:
        with self._conn.cursor() as cur:
            cur.execute(query)

    def execute_bulk_insert(self, query: str, values: Sequence[tuple[Any, ...]]) -> None:
        if not values:
            return
        with self._conn.cursor() as cur:
            execute_values(cur, query, values)

    def fetch_all(self, query: str) -> list[dict[str, Any]]:
        with self._conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(query)
            rows = cur.fetchall()
            logging.info(f"Executed query: {query} and fetched {len(rows)} rows")
            return [dict(row) for row in rows]
