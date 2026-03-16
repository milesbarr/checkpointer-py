from typing import Any, get_origin
import sqlite3

from .adapters import BaseAdapter, Mapping, MappingAdapter, SQLiteAdapter


class SkipCheckpoint(Exception):
    """Raised when a checkpoint already exists."""


class CheckpointContext:
    def __init__(
        self,
        adapter: BaseAdapter | Mapping | sqlite3.Connection,
        id: Any,
        version: Any = None,
    ):
        if isinstance(adapter, get_origin(Mapping)):
            adapter = MappingAdapter(adapter)
        elif isinstance(adapter, sqlite3.Connection):
            adapter = SQLiteAdapter(adapter)
        self._adapter = adapter
        self._id = id
        self._version = version

    def exists(self) -> bool:
        """Check whether the checkpoint already exists."""
        return self._adapter.exists(self._id, self._version)

    def skip_if_exists(self) -> None:
        """Skip execution if the checkpoint already exists."""
        if self.exists():
            raise SkipCheckpoint()

    def save(self) -> None:
        """Save the checkpoint."""
        self._adapter.save(self._id, self._version)

    def __enter__(self) -> "CheckpointContext":
        return self

    def __exit__(self, exc_type, exc_value, traceback) -> bool:
        """Handle context manager exit.

        Records successful checkpoint completion. Suppresses
        SkipCheckpoint exceptions to allow graceful skipping of
        duplicate work.
        """
        if exc_type is SkipCheckpoint:
            return True
        if exc_type is None:
            self.save()
        return False


def checkpoint(
    adapter: BaseAdapter | Mapping | sqlite3.Connection,
    id: Any,
    version: Any = None,
) -> CheckpointContext:
    return CheckpointContext(adapter, id, version)
