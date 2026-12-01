#!/usr/bin/env python3
"""Pitch a Game in One Line — make.fun entry.

Writes exactly one line of text (114 characters, 116 bytes UTF-8, no
trailing newline) to $MAKEFUN_OUTPUT_DIR/entry.txt (default
/output/entry.txt).

The line:
  MEND: you run a repair shop for broken hearts — every heart you mend
  ticks like a watch, and one of them is yours.

It was picked from 36 candidates, each scored 0-5 against the judge's five
criteria (see candidates.md in the work dir), then confirmed by blind A/B
testing against the real judge model (z-ai/glm-5.3-flash on OpenRouter,
reasoning effort high, published judge brief verbatim, every pair in both
orders, house scoring) — see README.md.

Deterministic: no network, no randomness, no environment secrets. Two runs
produce byte-identical output. The program verifies its own output: the
entry must pass the 1-140 character gate AND match EXPECTED_SHA256, and a
write-back read confirms the file on disk is byte-identical.
"""

import hashlib
import os

LINE = "MEND: you run a repair shop for broken hearts \u2014 every heart you mend ticks like a watch, and one of them is yours."

# sha256 of LINE encoded as UTF-8, no trailing newline. If the line ever
# changes, this must change with it — the program refuses to write an
# entry whose hash it does not recognise.
EXPECTED_SHA256 = "a4a69f681a5b886057c73e65b268c20b4f2d93e02c234ad49a63ce0d763e87f9"

ENTRY_BYTES = LINE.encode("utf-8")


def validate(data: bytes) -> None:
    """One check for every copy of the entry: gate + hash. Used at import
    time (so a bad edit fails before anything is written) and after the
    write-back read (so a partial write or encoding surprise fails loudly
    instead of submitting a corrupted entry)."""
    text = data.decode("utf-8")
    if not 1 <= len(text) <= 140:
        raise ValueError(f"entry is {len(text)} chars, outside the 1-140 gate")
    if hashlib.sha256(data).hexdigest() != EXPECTED_SHA256:
        raise ValueError("entry does not match EXPECTED_SHA256 — line and gate disagree")


# The competition gate is 1-140 characters; fail loudly at import time if a
# future edit ever pushes the line outside it, instead of silently writing
# a grader-rejected entry.
validate(ENTRY_BYTES)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(LINE)
    # Write-back verification: read the file back and run the same check,
    # so the file on disk is proven byte-identical to the validated entry.
    with open(path, "rb") as f:
        data = f.read()
    if data != ENTRY_BYTES:
        raise OSError(f"{path} does not match the entry line after write")
    validate(data)


if __name__ == "__main__":
    main()
