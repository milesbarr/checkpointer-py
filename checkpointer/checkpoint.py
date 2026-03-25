from typing import Any

from .adapters import ADAPTER_REGISTRY


type CheckpointStore = Any


class SkipCheckpoint(Exception):
    """Raised when a checkpoint already exists."""


class CheckpointContext:
    def __init__(self, store: CheckpointStore, key: Any, version: Any = None):
        for cls, factory in ADAPTER_REGISTRY.items():
            if isinstance(store, cls):
                adapter = factory(store)
                break
        else:
            raise TypeError(
                f"unsupported checkpoint store type {type(store).__name__!r}"
            )
        self._adapter = adapter
        self._key = key
        self._version = version

    def exists(self) -> bool:
        """Check whether the checkpoint already exists."""
        return self._adapter.exists(self._key, self._version)

    def skip_if_exists(self) -> None:
        """Skip execution if the checkpoint already exists."""
        if self.exists():
            raise SkipCheckpoint()

    def save(self) -> None:
        """Save the checkpoint."""
        self._adapter.save(self._key, self._version)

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
    store: CheckpointStore, key: Any, version: Any = None
) -> CheckpointContext:
    return CheckpointContext(store, key, version)
