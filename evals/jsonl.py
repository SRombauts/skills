"""Append to a validated JSONL file without joining adjacent records."""
from pathlib import Path


def ensure_separator(path: Path):
    # Call only after all existing records have been parsed and validated.
    if not path.exists():
        return
    with path.open("ab+") as stream:
        if stream.tell():
            stream.seek(-1, 2)
            if stream.read(1) != b"\n":
                stream.write(b"\n")
