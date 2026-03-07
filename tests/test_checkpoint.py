import sqlite3

from checkpointer import checkpoint


def test_checkpoint():
    con = sqlite3.connect(":memory:")
    cp = checkpoint(con, "test")
    assert not cp.exists()
    cp.save()
    assert cp.exists()
