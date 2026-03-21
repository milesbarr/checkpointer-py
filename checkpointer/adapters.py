from abc import ABC, abstractmethod
from collections.abc import MutableMapping
from hashlib import md5
from typing import Any
import json
import sqlite3


class BaseAdapter(ABC):
    """Abstract base class for checkpoint storage adapters."""

    @staticmethod
    def hash(value: Any) -> str:
        """Generate a deterministic hash of a value."""
        serialized = json.dumps(
            value, separators=(",", ":"), default=str, sort_keys=True
        )
        return md5(serialized.encode()).hexdigest()

    @abstractmethod
    def exists(self, key: Any, version: Any = None) -> bool:
        """Check if a checkpoint exists."""

    @abstractmethod
    def save(self, key: Any, version: Any = None) -> None:
        """Save a checkpoint."""


type Mapping = MutableMapping[str, str]


class MappingAdapter(BaseAdapter):
    """Adapter using a mutable mapping."""

    def __init__(self, mapping: Mapping) -> None:
        self._mapping = mapping

    def exists(self, key: Any, version: Any = None) -> bool:
        return self._mapping.get(self.hash(key)) == self.hash(version)

    def save(self, key: Any, version: Any = None) -> None:
        self._mapping[self.hash(key)] = self.hash(version)


class SQLiteAdapter(BaseAdapter):
    """Adapter using SQLite for persistent storage."""

    def __init__(
        self, con: sqlite3.Connection, table: str = "checkpoints"
    ) -> None:
        self._con = con
        self._table = table
        self._create_table()

    def _create_table(self) -> None:
        """Create the checkpoints table if it doesn't exist."""
        self._con.execute(
            f'CREATE TABLE IF NOT EXISTS "{self._table}" '
            "(key TEXT NOT NULL PRIMARY KEY, version TEXT)"
        )
        self._con.commit()

    def exists(self, key: Any, version: Any = None) -> bool:
        if not key:
            raise ValueError("key cannot be empty")
        row = self._con.execute(
            f'SELECT 1 FROM "{self._table}" WHERE key = ? AND version = ?',
            (self.hash(key), self.hash(version)),
        ).fetchone()
        return row is not None

    def save(self, key: Any, version: Any = None) -> None:
        if not key:
            raise ValueError("key cannot be empty")
        self._con.execute(
            f'INSERT OR REPLACE INTO "{self._table}" VALUES (?, ?)',
            (self.hash(key), self.hash(version)),
        )
        self._con.commit()


ADAPTER_REGISTRY = {
    BaseAdapter: lambda adapter: adapter,
    MutableMapping: lambda mapping: MappingAdapter(mapping),
    sqlite3.Connection: lambda con: SQLiteAdapter(con),
}
