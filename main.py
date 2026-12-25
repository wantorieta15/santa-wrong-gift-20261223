#!/usr/bin/env python3
"""Santa owns the mix-up: Timmy got Grandpa's chainsaw.

The line is built for a pairwise comedy judge. It opens in Santa's own
flustered voice ("Ho ho—oh no"), names the child, and admits the exact
wrong gift in the first half, so there is never any doubt this is Santa
excusing a misdelivery. The second half flips to the other side of the
swap: Timmy's teddy is at Grandpa's house already doing the chainsaw's
job, clearing the driveway ("already" sells the absurd speed, and
"driveway" needs no "outside"). Calling the teddy "he" personifies
him, so the last five words, "like he pays rent there", turn a cute
image into the punchline -- the teddy is not lost, he has moved in
like a tenant and taken over the chores.

The program is deterministic, standard library only. It validates the
fixed line, writes it directly to entry.txt in the output directory
(MAKEFUN_OUTPUT_DIR, default /output), sets mode 0644 explicitly, and
reads the bytes back to verify the exact contents and permissions.
"""

from __future__ import annotations

import os
import stat
import sys
from pathlib import Path

ENTRY_TEXT = (
    "Ho ho\u2014oh no, Timmy: that chainsaw was Grandpa's, and your "
    "teddy's already clearing his driveway like he pays rent there."
)
MAX_CHARACTERS = 200
OUTPUT_FILENAME = "entry.txt"
DEFAULT_OUTPUT_DIR = "/output"
OUTPUT_MODE = 0o644


def fail(message: str) -> int:
    """Print an error message to stderr and return a failure code."""
    print(f"error: {message}", file=sys.stderr)
    return 1


def validate_entry(text: str) -> str | None:
    """Return a validation error for *text*, or None when it is valid."""
    if not text:
        return "entry text must not be empty"
    if len(text) > MAX_CHARACTERS:
        return (
            f"entry text is {len(text)} characters; "
            f"the limit is {MAX_CHARACTERS}"
        )
    if "\n" in text or "\r" in text:
        return "entry text must be exactly one line"
    if text != text.strip():
        return "entry text must not have leading or trailing whitespace"
    return None


def output_path() -> Path:
    """Return the entry path inside MAKEFUN_OUTPUT_DIR or /output."""
    directory = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", DEFAULT_OUTPUT_DIR))
    return directory / OUTPUT_FILENAME


def write_entry(path: Path, text: str) -> None:
    """Create the output directory and write *text* plus one newline.

    The write goes straight to the final path -- no temporary file and
    no rename -- and the mode is set explicitly so the grader, running
    as another user, can always read the entry.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
        handle.write("\n")
    os.chmod(path, OUTPUT_MODE)


def verify_entry(path: Path, text: str) -> str | None:
    """Read *path* back as raw bytes and check contents and mode."""
    expected = text.encode("utf-8") + b"\n"
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        return "written entry starts with a UTF-8 BOM"
    if raw != expected:
        return "written entry bytes do not match the expected UTF-8 bytes"
    mode = stat.S_IMODE(path.stat().st_mode)
    if mode != OUTPUT_MODE:
        return f"written entry has mode {mode:04o}; expected 0644"
    return None


def main() -> int:
    """Validate, write, and verify the fixed entry text."""
    problem = validate_entry(ENTRY_TEXT)
    if problem is not None:
        return fail(problem)
    path = output_path()
    try:
        write_entry(path, ENTRY_TEXT)
        problem = verify_entry(path, ENTRY_TEXT)
    except OSError as error:
        return fail(str(error))
    if problem is not None:
        return fail(problem)
    print(f"wrote {len(ENTRY_TEXT)} characters to {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
