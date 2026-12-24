#!/bin/sh
# run-py.sh <script> [args...] -- launch a plugin script under a real Python 3.
#
# `python3` alone is not trustworthy: on Windows it can resolve to the
# Microsoft Store alias stub, which exists on PATH but exits non-zero
# without running anything. Candidates are probed by executing a trivial
# command, not `command -v`. The winner is cached so repeated hook events
# pay for one probe total, not one per event.

script=$1
shift

cache="${TMPDIR:-${TEMP:-${TMP:-/tmp}}}/mw-run-py-interpreter"

runs() {
    "$@" -c 'import sys; sys.exit(0 if sys.version_info[:2] >= (3, 9) else 1)' >/dev/null 2>&1
}

cand=""
if [ -f "$cache" ]; then
    IFS= read -r cand < "$cache"
    # deliberate word-splitting: cand may be "py -3"
    if [ -z "$cand" ] || ! runs $cand; then
        cand=""
    fi
fi

if [ -z "$cand" ]; then
    if runs python3; then
        cand="python3"
    elif runs python; then
        cand="python"
    elif command -v py >/dev/null 2>&1 && runs py -3; then
        cand="py -3"
    fi
    if [ -n "$cand" ]; then
        printf '%s\n' "$cand" > "$cache" 2>/dev/null || :
    fi
fi

if [ -z "$cand" ]; then
    echo "run-py.sh: no working Python 3.9+ interpreter (tried python3, python, py -3)" >&2
    exit 127
fi

exec $cand "$script" "$@"
