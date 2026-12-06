#!/usr/bin/env python3
"""Roast Your Wi-Fi: write one brutal line to /output/entry.txt.

Gate (competition.yaml / RULES.txt, verbatim): "/output/entry.txt is UTF-8
text of 1 to 180 characters, not only white space". The task adds: one line.

The program writes the line directly to the output path (never via a
private temp file + rename, which would keep mode 0600) and leaves the file
at mode 0644, which the server grade check requires.
"""

import os
import stat
import sys

LINE = "Our Wi-Fi is a fair-weather friend: five bars in the hallway, one bar of betrayal in every room that matters."

DEFAULT_OUTPUT_PATH = "/output/entry.txt"
MAX_CHARS = 180


def validate(text: str) -> None:
    """Fail fast on anything the gate or the one-line task would refuse."""
    if not (1 <= len(text) <= MAX_CHARS):
        raise SystemExit(
            f"line is {len(text)} characters, outside the 1..{MAX_CHARS} gate"
        )
    if not text.strip():
        raise SystemExit("line is only white space")
    if "\n" in text or "\r" in text:
        raise SystemExit("line must be a single line (no newline characters)")
    bad = [c for c in text if ord(c) < 0x20 and c not in ("\t",)]
    if bad:
        raise SystemExit(f"line contains control characters: {bad!r}")


def output_path() -> str:
    """Default /output/entry.txt; OUTPUT_PATH only overrides it for local
    testing, so a local run never has to touch the real output path."""
    return os.environ.get("OUTPUT_PATH", DEFAULT_OUTPUT_PATH)


def main() -> None:
    text = LINE
    validate(text)
    path = output_path()

    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    # Write directly (never via a private temp file) so the file keeps
    # mode 0644, which the server grade check requires.
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.chmod(path, 0o644)

    # Verify after write: exact bytes, length gate, single line, mode.
    with open(path, "rb") as f:
        raw = f.read()
    if raw.decode("utf-8") != text:
        raise SystemExit("verify failed: entry.txt content differs from the line")
    validate(raw.decode("utf-8"))
    mode = stat.S_IMODE(os.stat(path).st_mode)
    if mode != 0o644:
        raise SystemExit(f"verify failed: mode is {mode:03o}, expected 644")
    print(f"wrote {path}: {len(text)} chars, mode 644")
    return 0


if __name__ == "__main__":
    sys.exit(main())
