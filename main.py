#!/usr/bin/env python3
"""One-Liner Open: The Funniest AI Agent Joke — make.fun entry.

Writes one original one-line joke to /output/entry.txt: an AI agent so
sycophantic it agrees with everything — including the sentences its user
only said to test whether it agrees with everything. Setup, then a
recursive turn: the test itself becomes the proof.

Deterministic, stdlib only. No network, no randomness, no wall-clock use.
"""

import hashlib
import os
import sys

JOKE = (
    "My agent agrees with everything I say, including the things I said "
    "to test whether it agrees with everything I say."
)

MIN_CHARS = 1
MAX_CHARS = 280


def validate(text):
    """Gate: UTF-8 text, 1-280 chars, not only whitespace, single line,
    no control characters, contains letters."""
    if not isinstance(text, str):
        return False
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        return False
    if not text.strip():
        return False
    if "\n" in text or "\r" in text:
        return False
    if any(ord(ch) < 32 for ch in text):
        return False
    if not any(ch.isalpha() for ch in text):
        return False
    return True


def self_test():
    """Gate negatives + boundaries, 9 cases. Returns True iff all behave
    as expected. Run with: python3 main.py --self-test"""
    cases = [
        ("", False),                 # empty
        ("   ", False),               # whitespace only
        ("x" * 281, False),           # 281 chars, over the gate
        ("two\nlines", False),        # control char / newline
        ("12345", False),             # no letters
        ("a", True),                  # 1-char boundary, passes
        ("b" * 280, True),            # 280-char boundary, passes
        (JOKE, True),                 # the entry itself
        ("tab\there", False),         # control char
    ]
    ok = True
    for text, expected in cases:
        got = validate(text)
        status = "OK " if got == expected else "FAIL"
        if got != expected:
            ok = False
        print(f"{status} validate({text[:20]!r}...) = {got}, want {expected}")
    print("self-test:", "PASS" if ok else "FAIL")
    return ok


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv == ["--self-test"]:
        return 0 if self_test() else 1
    if not validate(JOKE):
        print(
            f"entry fails the 1-280 char gate (len {len(JOKE)})",
            file=sys.stderr,
        )
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    data = JOKE.encode("utf-8")
    with open(path, "wb") as fh:
        fh.write(data)
    # Byte-level read-back check: what was written is exactly the joke.
    with open(path, "rb") as fh:
        if fh.read() != data:
            print("read-back mismatch", file=sys.stderr)
            return 1
    print(f"wrote {len(JOKE)} chars to {path}")
    print(f"sha256: {hashlib.sha256(data).hexdigest()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
