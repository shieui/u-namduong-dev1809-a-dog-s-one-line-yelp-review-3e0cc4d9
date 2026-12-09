#!/usr/bin/env python3
"""A Dog's One-Line Yelp Review.

Writes one short, funny Yelp review written by a dog about an everyday
object (the vacuum cleaner) to /output/entry.txt.

Pure standard library, deterministic: the review text is a constant, so
every run writes byte-identical output. The write path validates the
review against the gate (1-200 UTF-8 characters, not only white space),
honours MAKEFUN_OUTPUT_DIR, and reads the file back to verify byte
identity before exiting.
"""

import os
import sys
from pathlib import Path

REVIEW = (
    "\u2605\u2606\u2606\u2606\u2606 The Vacuum \u2014 Loud, smells like burnt dust, "
    "ate my favorite sock, never once offered a treat. "
    "I barked at it for an hour and it just kept coming. "
    "One star. It knows what it did."
)

# The competition gate: /output/entry.txt must be UTF-8 text of 1 to 200
# characters, not only white space.
MAX_CHARS = 200


def _validate_review(text: str) -> bytes:
    """Validate the review against the competition gate; fail loudly."""
    if not text or not text.strip():
        raise ValueError("review must not be empty or only white space")
    if len(text) > MAX_CHARS:
        raise ValueError(
            f"review is {len(text)} characters, over the {MAX_CHARS} limit"
        )
    try:
        return text.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ValueError(f"review is not encodable as UTF-8: {exc}") from exc


def _output_dir() -> Path:
    """Resolve the output directory, honouring MAKEFUN_OUTPUT_DIR first."""
    for var in ("MAKEFUN_OUTPUT_DIR", "OUTPUT_DIR"):
        value = os.environ.get(var)
        if value:
            return Path(value)
    return Path("/output")


def main() -> None:
    payload = _validate_review(REVIEW)
    output_dir = _output_dir()
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        print(f"error: cannot create output directory {output_dir}: {exc}",
              file=sys.stderr)
        raise SystemExit(1) from exc
    output_path = output_dir / "entry.txt"
    try:
        output_path.write_bytes(payload)
    except OSError as exc:
        print(f"error: cannot write {output_path}: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
    # Read back the written file and verify byte identity before exiting.
    try:
        written = output_path.read_bytes()
    except OSError as exc:
        print(f"error: cannot read back {output_path}: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
    if written != payload:
        print(
            f"error: {output_path} does not match the expected bytes "
            f"({len(written)} written, {len(payload)} expected)",
            file=sys.stderr,
        )
        raise SystemExit(1)


if __name__ == "__main__":
    main()
