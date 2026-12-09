#!/usr/bin/env python3
"""64-Maze Blitz -- fastest Python maze solver.

Reads a batch of mazes and writes, one line per maze, the length of the
shortest 4-directional path from 'S' to 'E', or -1 when unreachable.

Invocation (all three must work):
  1. No arguments: solve every *.in file in /input, write *.out in /output.
  2. One or more file paths: solve each, write <stem>.out next to it
     (and also into /output when that directory exists).
  3. No arguments and no /input directory: read stdin, write stdout.

Strategy: BFS over bitsets. Each row of a maze is one Python int used as
a bit mask (bit (C-1-c) == column c). One BFS level expands a whole row
with a handful of C-level big-int ops (shifts / ors / ands); only rows
touching the current frontier are visited, so long corridors cost almost
nothing per level while open areas expand a full row at a time.
"""

import os
import sys

# bytes.translate table: '#' -> '1', everything else -> '0', so a row
# becomes a binary string that int(..., 2) turns into a wall bit mask.
_TR = bytes(bytearray(b"0") * 256)
_TR = _TR[:35] + b"1" + _TR[36:]


def solve_one(R, C, rows):
    """Shortest S->E distance in one maze, or -1. rows: list of bytes."""
    walls = [0] * R
    sr = sc = er = ec = -1
    for r, rb in enumerate(rows):
        walls[r] = int(rb.translate(_TR), 2)
        j = rb.find(b"S")
        if j >= 0:
            sr, sc = r, j
        j = rb.find(b"E")
        if j >= 0:
            er, ec = r, j
    if sr < 0 or er < 0:  # malformed maze; no start or no goal
        return -1
    if sr == er and sc == ec:
        return 0
    # Fast path: no walls at all -> shortest path is Manhattan distance.
    if not any(walls):
        return abs(sr - er) + abs(sc - ec)

    full = (1 << C) - 1
    # open[r]: bits of cells that can be stepped on (not a wall).
    openr = [full & ~w for w in walls]

    sbit = 1 << (C - 1 - sc)
    ebit = 1 << (C - 1 - ec)

    vis = [0] * R
    cur = [0] * R
    nxt = [0] * R
    cur[sr] = sbit
    vis[sr] = sbit
    active = [sr]
    dist = 0
    while active:
        if cur[er] & ebit:
            return dist
        cands = set()
        for r in active:
            cands.add(r)
            if r:
                cands.add(r - 1)
            if r + 1 < R:
                cands.add(r + 1)
        nxt_active = []
        for r in cands:
            f = cur[r]
            m = f | (f << 1) | (f >> 1)
            if r:
                m |= cur[r - 1]
            if r + 1 < R:
                m |= cur[r + 1]
            m &= openr[r] & ~vis[r]
            if m:
                nxt[r] = m
                vis[r] |= m
                nxt_active.append(r)
        if not nxt_active:
            return -1
        for r in active:
            cur[r] = 0
        cur, nxt = nxt, cur
        active = nxt_active
        dist += 1
    return -1


def solve_batch(data):
    """Parse one whole input file (bytes) and return the answer lines."""
    toks = data.split()
    if not toks:
        return []
    t = int(toks[0])
    out = []
    i = 1
    n = len(toks)
    for _ in range(t):
        if i + 1 >= n:
            break
        R = int(toks[i])
        C = int(toks[i + 1])
        i += 2
        rows = toks[i:i + R]
        i += R
        out.append(str(solve_one(R, C, rows)))
    return out


def write_out(path, lines):
    with open(path, "wb") as f:
        f.write(("\n".join(lines) + "\n").encode())


def main(argv):
    if argv:
        # Mode 2: explicit input file path(s).
        outdir = "/output" if os.path.isdir("/output") else None
        for path in argv:
            with open(path, "rb") as f:
                lines = solve_batch(f.read())
            stem = os.path.splitext(os.path.basename(path))[0]
            write_out(os.path.join(os.path.dirname(path) or ".",
                                   stem + ".out"), lines)
            if outdir is not None:
                write_out(os.path.join(outdir, stem + ".out"), lines)
        return 0

    if os.path.isdir("/input"):
        # Mode 1: batch mode used by the grader.
        os.makedirs("/output", exist_ok=True)
        names = sorted(fn for fn in os.listdir("/input")
                       if fn.endswith(".in"))
        for fn in names:
            with open(os.path.join("/input", fn), "rb") as f:
                lines = solve_batch(f.read())
            write_out(os.path.join("/output", fn[:-3] + ".out"), lines)
        return 0

    # Mode 3: stdin -> stdout.
    lines = solve_batch(sys.stdin.buffer.read())
    sys.stdout.write("\n".join(lines) + ("\n" if lines else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
