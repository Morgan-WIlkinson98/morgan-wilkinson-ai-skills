#!/usr/bin/env python3
"""roll — draw random entries from a video-shorts format bank file.

    python3 roll.py <format-file.md> [N]

Prints N random `- ` bullet entries (default 3), each tagged with the
nearest preceding ##/### heading so the bank it came from is clear.
Uses SystemRandom — every run is a real draw, not the model's idea of
random. Pass --unique if N picks must all differ (default anyway —
sampling is without replacement).

Stdlib-only, like the repo's other tools.
"""

import random
import re
import sys

# Windows consoles default to cp1252 — bank files carry UTF-8 em-dashes.
# Force UTF-8 out so piped output stays clean for the caller; on a real
# cp1252 terminal it degrades rather than crashes.
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

BULLET = re.compile(r"^-\s+(.+?)\s*$")
HEADING = re.compile(r"^#{2,3}\s+(.+?)\s*$")


def entries(path):
    """[(heading, text)] for every top-level `- ` bullet in the file."""
    out, heading = [], ""
    with open(path, encoding="utf-8") as f:
        for line in f:
            h = HEADING.match(line)
            if h:
                heading = h.group(1)
                continue
            b = BULLET.match(line)
            if b and not b.group(1).startswith("**Status"):
                out.append((heading, b.group(1)))
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit("usage: roll.py <format-file.md> [N]")
    n = int(args[1]) if len(args) > 1 else 3
    pool = entries(args[0])
    if not pool:
        sys.exit(f"no bank entries found in {args[0]}")
    rng = random.SystemRandom()
    for heading, text in rng.sample(pool, min(n, len(pool))):
        print(f"[{heading}] {text}")


if __name__ == "__main__":
    main()
