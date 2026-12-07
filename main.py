#!/usr/bin/env python3
"""Entry for make.fun's "One-Liner Open: The Funniest AI Agent Joke".

The bit: an agent so eager to please that it agrees with everything its
user says — even the sentences the user only spoke to find out whether it
agrees with everything. The setup promises a sycophant; the turn reveals
the test itself was the trap, and the agent walked straight into it twice:
once by agreeing, once by proving the test right.

What this file does is deliberately boring: it checks the joke against the
competition's gate (a single line of 1 to 280 characters) and writes it,
byte for byte, to entry.txt. Run it twice and the bytes come out identical.
"""

from __future__ import annotations

import hashlib
import os
import sys

JOKE = (
    "My agent agrees with everything I say, including the things I said "
    "to test whether it agrees with everything I say."
)

GATE_MIN = 1
GATE_MAX = 280
OUTPUT_NAME = "entry.txt"


def problems(text: str) -> list[str]:
    """List every way `text` breaks the one-line gate; empty means valid."""
    found: list[str] = []
    if not isinstance(text, str):
        return ["not text"]
    if len(text) < GATE_MIN:
        found.append("too short")
    if len(text) > GATE_MAX:
        found.append("too long")
    if text.strip() == "":
        found.append("blank")
    if any(ch in text for ch in "\r\n"):
        found.append("more than one line")
    if any(ord(ch) < 32 for ch in text):
        found.append("control character")
    if not any(ch.isalpha() for ch in text):
        found.append("no letters")
    return found


def valid(text: str) -> bool:
    """True when `text` clears every part of the gate."""
    return not problems(text)


def run_self_test() -> bool:
    """Exercise the gate on purpose-built edge cases.

    Nine cases: the failures the gate must catch, plus the two boundary
    lengths and the entry itself, which must all pass. Invoke with:
    python3 main.py --self-test
    """
    cases: list[tuple[str, str, bool]] = [
        ("empty", "", False),
        ("spaces only", "   ", False),
        ("one over the limit", "x" * 281, False),
        ("a newline inside", "two\nlines", False),
        ("digits only", "12345", False),
        ("one character", "a", True),
        ("exactly at the limit", "b" * 280, True),
        ("the entry itself", JOKE, True),
        ("a tab inside", "tab\there", False),
    ]
    passed = True
    for label, text, want in cases:
        got = valid(text)
        mark = "OK  " if got == want else "FAIL"
        if got != want:
            passed = False
        print(f"{mark} {label}: valid={got}, want {want}")
    print("self-test:", "PASS" if passed else "FAIL")
    return passed


def write_entry() -> int:
    """Validate the joke, write it out, and read it back to be sure."""
    flaws = problems(JOKE)
    if flaws:
        print(f"entry breaks the gate: {', '.join(flaws)}", file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, OUTPUT_NAME)
    data = JOKE.encode("utf-8")
    with open(path, "wb") as handle:
        handle.write(data)
    with open(path, "rb") as handle:
        if handle.read() != data:
            print("read-back mismatch: disk differs from memory", file=sys.stderr)
            return 1
    print(f"wrote {len(JOKE)} characters ({len(data)} bytes) to {path}")
    print(f"sha256: {hashlib.sha256(data).hexdigest()}")
    return 0


def main(argv: list[str] | None = None) -> int:
    """Entry point: --self-test runs the gate checks, otherwise write."""
    args = list(sys.argv[1:] if argv is None else argv)
    if args == ["--self-test"]:
        return 0 if run_self_test() else 1
    return write_entry()


if __name__ == "__main__":
    raise SystemExit(main())
