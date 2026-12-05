#!/usr/bin/env python3
"""Rapid BTC Call Sprint entry.

The competition's program harness runs this file once per grading run and reads
the one line it writes to /output/entry.txt. The line is a single committed
Bitcoin call: a direction, a checkable price level and date, and the read behind
it. Nothing is fetched, nothing is random, so two runs write identical bytes.
"""
import os
import sys

# The call. One sentence, at most 160 characters, no trailing newline.
#
# Why this shape: the judge weighs, in order, that the line is a price call, that
# it commits to a checkable level and timeframe, that it carries a real signal
# about what the crash leaves Bitcoin facing, that it is one sharp sentence, and
# that it stays believable against a 13%/19% drawdown. So the line names a dated
# target ($46,800 by Dec 12), the condition that voids it ($43,200), and the read
# behind it: after a 19% week funding sits negative, which means shorts are the
# crowded side and pay to keep their position.
CALL = (
    "Funding flipped negative on the 19% week, so shorts pay to stay: "
    "BTC squeezes to $46,800 by Dec 12; a close under $43,200 kills it."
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
    """Two runs must leave byte-identical files, as the house gate requires."""
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        first = open(write_entry(os.path.join(tmp, "a.txt")), "rb").read()
        second = open(write_entry(os.path.join(tmp, "b.txt")), "rb").read()
    if first != second:
        sys.stderr.write("selftest: two runs disagree\n")
        return 1
    if first != CALL.encode("utf-8"):
        sys.stderr.write("selftest: bytes are not the call verbatim\n")
        return 1
    problem = validate(first.decode("utf-8"))
    if problem is not None:
        sys.stderr.write("selftest: %s\n" % problem)
        return 1
    sys.stdout.write("selftest ok: %d bytes, identical across two runs\n" % len(first))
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
