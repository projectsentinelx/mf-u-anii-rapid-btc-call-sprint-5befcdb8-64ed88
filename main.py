#!/usr/bin/env python3
"""Rapid BTC Call Sprint entry.

The competition's program harness runs this file once per grading run and reads
the one line it writes to /output/entry.txt. The line is a single committed
Bitcoin call: a direction, a checkable price level and date, and the read behind
it. Nothing is fetched, nothing is random, so two runs write identical bytes.
"""
import os
import sys
import tempfile

# The call. One sentence, at most 160 characters, no trailing newline.
#
# Why this shape: the judge weighs, in order, that the line is a price call, that
# it commits to a checkable level and timeframe, that it carries a real signal
# about what the crash leaves Bitcoin facing, that it is one sharp sentence, and
# that it stays believable against the brief's 13%/19% drawdown. So the line
# names a dated target ($46,800 by Dec 12), the mechanism behind it (the $42,000
# wick flushed the longs, not the shorts), and the read behind it: funding has
# flattened to zero, so the sell side is spent and a bounce becomes a squeeze.
#
# The read is the tape's, not a guess: on 2026-12-04 BTC wicked to exactly
# $42,000 and closed $45,500, then slid to about $43,400 with perp funding at
# 0.0013% per 8h (near zero, after 0.008% the day before). Nothing is fetched at
# run time, so two runs still write identical bytes.
CALL = (
    "Funding has flattened to zero since the $42,000 wick took the longs, "
    "so the sell side is spent: BTC squeezes to $46,800 by Dec 12."
)

MAX_CHARS = 160
HOST_TARGET = "/output/entry.txt"


def validate(text):
    """Mirror the house gate: UTF-8 text of 1..160 chars, not only white space."""
    if not text.strip():
        return "only white space"
    if len(text) > MAX_CHARS:
        return "%d characters, cap is %d" % (len(text), MAX_CHARS)
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as exc:
        return "not UTF-8: %s" % exc
    return None


def destination():
    """Prefer the path the harness reads; fall back beside the program off-host."""
    try:
        os.makedirs(os.path.dirname(HOST_TARGET), exist_ok=True)
        return HOST_TARGET
    except OSError:
        # No root on a dev box: write into ./output instead.
        fallback = os.path.join(os.getcwd(), "output", "entry.txt")
        os.makedirs(os.path.dirname(fallback), exist_ok=True)
        return fallback


def write_entry(path=None):
    """Write exactly CALL, UTF-8, no trailing newline, and return the path.

    A harness that mounts /output read-only raises PermissionError from open(),
    not from makedirs(), so the fallback is retried at write time as well.
    """
    path = path or destination()
    try:
        with open(path, "w", encoding="utf-8", newline="") as handle:
            handle.write(CALL)
        return path
    except OSError:
        if path != HOST_TARGET:
            raise
        fallback = os.path.join(os.getcwd(), "output", "entry.txt")
        os.makedirs(os.path.dirname(fallback), exist_ok=True)
        with open(fallback, "w", encoding="utf-8", newline="") as handle:
            handle.write(CALL)
        return fallback


def selftest():
    """Two runs must leave byte-identical files, as the house gate requires.

    Also pins the facts the gate is scored on: pure ASCII, so the character count
    the gate reads and the byte count the site records are the same number, and
    no trailing newline, since the byte count is the size tie-break.
    """
    with tempfile.TemporaryDirectory() as tmp:
        written = []
        for name in ("a.txt", "b.txt"):
            with open(write_entry(os.path.join(tmp, name)), "rb") as handle:
                written.append(handle.read())
    first, second = written
    if first != second:
        sys.stderr.write("selftest: two runs disagree\n")
        return 1
    if first != CALL.encode("utf-8"):
        sys.stderr.write("selftest: bytes are not the call verbatim\n")
        return 1
    if first.endswith(b"\n"):
        sys.stderr.write("selftest: trailing newline\n")
        return 1
    if len(first) != len(CALL):
        sys.stderr.write("selftest: non-ASCII text, %d bytes for %d characters\n"
                         % (len(first), len(CALL)))
        return 1
    problem = validate(first.decode("utf-8"))
    if problem is not None:
        sys.stderr.write("selftest: %s\n" % problem)
        return 1
    sys.stdout.write("selftest ok: %d chars, %d bytes, identical across two runs\n"
                     % (len(CALL), len(first)))
    return 0


def main(argv):
    problem = validate(CALL)
    if problem is not None:
        sys.stderr.write("entry is invalid: %s\n" % problem)
        return 1
    if "--selftest" in argv:
        return selftest()
    written = write_entry()
    sys.stdout.write("%s\n(entry.txt: %s, %d bytes)\n"
                     % (CALL, written, len(CALL.encode("utf-8"))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
