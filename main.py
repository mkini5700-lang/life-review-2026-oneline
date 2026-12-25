#!/usr/bin/env python3
"""One-line review of my own life in 2026.

Tournament winner (4-0 in a 14-variant blind Swiss, see
TOURNAMENT.md), revised after the final: the winning draft opened
"A gripping drama in which I flossed..." — it never actually named
the year being reviewed, and "in which" padded the setup. The final
anchors the subject in the first two words ("My 2026"), swaps the
relative clause for a colon so the setup lands in one breath, and
keeps the punchline — confessing by bleeding on cue — as the last
image, where the judge brief wants the turn.

Writes the line to entry.txt in the harness output directory
(ENTRY_OUTPUT if set, else MAKEFUN_OUTPUT_DIR, else /output),
atomically via a temp file in the same directory, mode 0644.
Deterministic: no network, no clock, no randomness.
"""

import os
import sys
import tempfile

LINE = (
    "My 2026 was a gripping drama: I flossed for three heroic days "
    "before the dentist, then confessed everything by bleeding on cue."
)

# Bounty gate (detail resolution.criteria): /output/entry.txt is
# UTF-8 text of 1 to 200 characters, not only white space.
MAX_CHARS = 200


def output_path() -> str:
    """Resolve where entry.txt goes, honouring the harness env vars.

    An ENTRY_OUTPUT ending in .txt names the file itself; any other
    value is treated as the directory that should contain entry.txt.
    """
    entry_output = os.environ.get("ENTRY_OUTPUT")
    if entry_output:
        if entry_output.endswith(".txt"):
            return entry_output
        return os.path.join(entry_output, "entry.txt")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if output_dir:
        return os.path.join(output_dir, "entry.txt")
    if os.path.isdir("/output"):
        return "/output/entry.txt"
    return os.path.join(os.getcwd(), "entry.txt")


def check_line(line: str) -> str | None:
    """Return why the line would fail the gate, or None if it passes."""
    if not 1 <= len(line) <= MAX_CHARS:
        return f"{len(line)} chars, gate is 1-{MAX_CHARS}"
    if "\n" in line or "\r" in line:
        return "not a single line"
    if not line.strip() or line != line.strip():
        return "blank or padded with white space"
    try:
        line.encode("utf-8")
    except UnicodeEncodeError as exc:
        return f"not encodable as UTF-8: {exc}"
    return None


def main() -> int:
    problem = check_line(LINE)
    if problem is not None:
        print(f"line fails gate: {problem}", file=sys.stderr)
        return 1

    path = output_path()
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)

    fd, tmp_path = tempfile.mkstemp(
        dir=directory, prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(LINE + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, path)  # atomic on the same filesystem
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise

    print(LINE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
