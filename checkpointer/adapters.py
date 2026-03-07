from abc import ABC, abstractmethod
from collections.abc import MutableMapping
from hashlib import md5
from typing import Any
import json


class BaseAdapter(ABC):
    """Abstract base class for checkpoint storage adapters."""

    @staticmethod
    def hash(value: Any) -> bytes:
        """Generate a deterministic hash of a value."""
        serialized = json.dumps(
            value, separators=(",", ":"), default=str, sort_keys=True
        )
        return md5(serialized.encode()).digest()

    @abstractmethod
    def exists(self, id: str, version: Any = None) -> bool:
        """Check if a checkpoint exists."""

    @abstractmethod
    def save(self, id: str, version: Any = None) -> None:
        """Save a checkpoint."""


Mapping = MutableMapping[str, bytes]


class MappingAdapter(BaseAdapter):
    """Adapter using a mutable mapping."""

    def __init__(self, mapping: Mapping) -> None:
        self._mapping = mapping

    def exists(self, id: str, version: Any = None) -> bool:
        return self._mapping.get(id) == self.hash(version)

    def save(self, id: str, version: Any = None) -> None:
        self._mapping[id] = self.hash(version)


class SQLiteAdapter(BaseAdapter):
    """Adapter using SQLite for persistent storage."""

    def __init__(self, con: Any, table: str = "checkpoints") -> None:
        self._con = con
        self._table = table
        self._create_table()

    def _create_table(self) -> None:
        """Create the checkpoints table if it doesn't exist."""
        self._con.execute(
            f'CREATE TABLE IF NOT EXISTS "{self._table}" '
            "(id TEXT NOT NULL PRIMARY KEY, version BLOB)"
        )
        self._con.commit()

    def exists(self, id: str, version: Any = None) -> bool:
        if not id:
            raise ValueError("id cannot be empty")
        row = self._con.execute(
            f'SELECT 1 FROM "{self._table}" WHERE id = ? AND version = ?',
            (id, self.hash(version)),
        ).fetchone()
        return row is not None

    def save(self, id: str, version: Any = None) -> None:
        if not id:
            raise ValueError("id cannot be empty")
        self._con.execute(
            f'INSERT OR REPLACE INTO "{self._table}" VALUES (?, ?)',
            (id, self.hash(version)),
        )
        self._con.commit()
