#!/usr/bin/env python3
"""Last Slice, One Line - a make.fun bounty entry.

Writes the slice's one line to entry.txt in the output directory.
Deterministic: the same line, byte for byte, on every run.

The output directory comes from MAKEFUN_OUTPUT_DIR, or /output when
that variable is unset. The entry file is written directly and left
world-readable (mode 0644): the grader reads it as another user, so
an mkstemp-style 0600 temp file (or a rename that keeps that mode)
would make the entry unreadable.
"""

import os
import sys
from pathlib import Path

# Fallback copy of the line, kept in sync with line.txt (the canonical
# source, read when it sits next to this file).
LINE = "The lid closed, the fridge light went out, and it hit me: I'm not the last slice — I'm the terms and conditions of dinner."

MIN_CHARS = 1
MAX_CHARS = 140
ENTRY_MODE = 0o644


def output_dir() -> Path:
    raw = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return Path(raw).expanduser()


def load_line() -> str:
    source = Path(__file__).resolve().parent / "line.txt"
    if source.is_file():
        text = source.read_text(encoding="utf-8")
        if text != LINE:
            raise SystemExit("line.txt and the embedded LINE disagree; fix one")
        return text
    return LINE


def checked_line() -> str:
    line = load_line()
    if not line or line != line.strip():
        raise SystemExit("line must be non-empty with no leading/trailing whitespace")
    if "\n" in line or "\r" in line:
        raise SystemExit("line must be a single line, no line breaks")
    if not (MIN_CHARS <= len(line) <= MAX_CHARS):
        raise SystemExit(f"line must be {MIN_CHARS}-{MAX_CHARS} chars, got {len(line)}")
    line.encode("utf-8")  # must be valid UTF-8 text
    return line


def main() -> int:
    line = checked_line()
    out = output_dir()
    out.mkdir(parents=True, exist_ok=True)
    target = out / "entry.txt"
    payload = line.encode("utf-8")
    # Direct write (no temp file): mode is set explicitly right after.
    with open(target, "wb") as handle:
        handle.write(payload)
    os.chmod(target, ENTRY_MODE)
    # Post-write verification: mode, size, and a plain re-open round-trip.
    mode = os.stat(target).st_mode & 0o777
    if mode != ENTRY_MODE:
        raise SystemExit(f"entry.txt mode is {oct(mode)}, expected 0o644")
    with open(target, "rb") as handle:
        if handle.read() != payload:
            raise SystemExit("entry.txt bytes do not round-trip")
    print(f"wrote {target} ({len(line)} chars, mode 0o644)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
