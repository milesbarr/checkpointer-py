from typing import Any

from .adapters import ADAPTER_REGISTRY


type Checkpoints = Any


class SkipCheckpoint(Exception):
    """Raised when a checkpoint already exists."""


class CheckpointContext:
    def __init__(
        self, checkpoints: Checkpoints, key: Any, version: Any = None
    ):
        for cls, factory in ADAPTER_REGISTRY.items():
            if isinstance(checkpoints, cls):
                adapter = factory(checkpoints)
                break
        else:
            raise TypeError(
                f"unsupported checkpoints type {type(checkpoints).__name__!r}"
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
    checkpoints: Checkpoints, key: Any, version: Any = None
) -> CheckpointContext:
    return CheckpointContext(checkpoints, key, version)
