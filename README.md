# Checkpointer

A lightweight library for application checkpointing in Python. Checkpoints allow
an application to skip expensive or redundant computation by remembering that a
step has already completed.

## Installation

Install directly from GitHub:

```sh
pip install git+https://github.com/milesbarr/checkpointer-py@main
```

Or clone the repository and install locally:

```sh
git clone https://github.com/milesbarr/checkpointer-py.git
cd checkpointer-py
pip install .
```

## Usage

Store checkpoints in a file with `shelve`:

```python
import shelve
from checkpointer import checkpoint

with shelve.open("checkpoints") as checkpoints:
    with checkpoint(checkpoints, "my-task", version=1) as cp:
        # Skip work if this checkpoint already exists.
        cp.skip_if_exists()
        # Expensive work goes here...
        ...
    # The checkpoint will be recorded automatically when the block exits.
```

Store checkpoints in a SQLite database:

```python
from checkpointer import checkpoint
import sqlite3

con = sqlite3.connect(":memory:")
with checkpoint(con, "my-task", version=1) as cp:
        # Skip work if this checkpoint already exists.
        cp.skip_if_exists()
        # Expensive work goes here.
        ...
    # The checkpoint will be recorded automatically when the block exits.
```

## Example

Process files in a directory only if they have changed since the last
checkpoint:

```python
from checkpointer import checkpoint
from pathlib import Path
import shelve

directory = Path("data")
with shelve.open("checkpoints") as checkpoints:
    for file in directory.glob("*.txt"):
        with checkpoint(checkpoints, file, file.stat().st_mtime) as cp:
            cp.skip_if_exists()
            process_file(file)
```

## License

This project is licensed under the [MIT License](LICENSE).
