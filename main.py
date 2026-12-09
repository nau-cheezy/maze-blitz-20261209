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
nothing per level while open areas expand a full row at a time. When the
frontier is narrow (few live cells), levels expand cell by cell from a
queue instead, avoiding the per-level candidate-row rebuild. A malformed
batch (fewer mazes than declared) is rejected with a nonzero exit and no
partial output.
"""

import os
import sys

# bytes.translate table: '#' -> '1', everything else -> '0', so a row
# becomes a binary string that int(..., 2) turns into a wall bit mask.
_TR = bytes(bytearray(b"0") * 256)
_TR = _TR[:35] + b"1" + _TR[36:]


# Frontier at or below this many live cells expands cell by cell
# (queue path); wider frontiers use the bitset expansion.
_QUEUE_MAX = 32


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
        nxt_active = []
        # Narrow frontier (few live cells): expand cell by cell from a
        # queue instead of rebuilding a candidate-row set and a frontier
        # list per level. Wide frontier: keep the bitset expansion,
        # which advances a whole row with a few big-int ops. Both paths
        # mark cells visited on entry and advance exactly one BFS level,
        # so the answers are identical.
        width = 0
        for r in active:
            width += cur[r].bit_count()
        if width <= _QUEUE_MAX:
            top = 1 << (C - 1)
            for r in active:
                # Free (open, unvisited) bits per row touched by this
                # row's cells; kept in locals and cleared as cells are
                # claimed, so each neighbour test is one int AND. Only
                # this row's cells write to these three rows during
                # this loop, so the locals stay in sync with vis.
                avail = openr[r] & ~vis[r]
                avail_up = openr[r - 1] & ~vis[r - 1] if r else 0
                avail_dn = openr[r + 1] & ~vis[r + 1] if r + 1 < R else 0
                f = cur[r]
                while f:
                    lsb = f & -f
                    f ^= lsb
                    # Column c lives at bit (C-1-c); left neighbour is
                    # one bit higher, right neighbour one bit lower.
                    if lsb > 1:  # right neighbour exists (c + 1 < C)
                        bit = lsb >> 1
                        if avail & bit:
                            if not nxt[r]:
                                nxt_active.append(r)
                            nxt[r] |= bit
                            vis[r] |= bit
                            avail &= ~bit
                    if lsb < top:  # left neighbour (c > 0)
                        bit = lsb << 1
                        if avail & bit:
                            if not nxt[r]:
                                nxt_active.append(r)
                            nxt[r] |= bit
                            vis[r] |= bit
                            avail &= ~bit
                    if r and avail_up & lsb:
                        if not nxt[r - 1]:
                            nxt_active.append(r - 1)
                        nxt[r - 1] |= lsb
                        vis[r - 1] |= lsb
                        avail_up &= ~lsb
                    if r + 1 < R and avail_dn & lsb:
                        if not nxt[r + 1]:
                            nxt_active.append(r + 1)
                        nxt[r + 1] |= lsb
                        vis[r + 1] |= lsb
                        avail_dn &= ~lsb
        else:
            cands = set()
            for r in active:
                cands.add(r)
                if r:
                    cands.add(r - 1)
                if r + 1 < R:
                    cands.add(r + 1)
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
    """Parse one whole input file (bytes) and return the answer lines.

    Raises ValueError on a truncated batch (a declared maze missing its
    dimensions or rows) or on non-numeric tokens, so callers emit no
    partial output for a malformed batch.
    """
    toks = data.split()
    if not toks:
        return []
    t = int(toks[0])
    out = []
    i = 1
    n = len(toks)
    for _ in range(t):
        if i + 2 > n:
            raise ValueError("truncated batch: missing maze dimensions")
        R = int(toks[i])
        C = int(toks[i + 1])
        i += 2
        if i + R > n:
            raise ValueError("truncated batch: missing maze rows")
        rows = toks[i:i + R]
        i += R
        out.append(str(solve_one(R, C, rows)))
    return out


def write_out(path, lines):
    with open(path, "wb") as f:
        f.write(("\n".join(lines) + "\n").encode())


def main(argv):
    try:
        return _run(argv)
    except ValueError as exc:
        # Malformed batch (truncated, non-numeric): no partial output,
        # nonzero exit.
        print(f"error: {exc}", file=sys.stderr)
        return 2


def _run(argv):
    if argv:
        # Mode 2: explicit input file path(s).
        outdir = "/output" if os.path.isdir("/output") else None
        for path in argv:
            with open(path, "rb") as f:
                lines = solve_batch(f.read())
            stem = os.path.splitext(os.path.basename(path))[0]
            # Write /output FIRST: the directory next to the input may
            # be read-only, and a failed side write must not kill the
            # /output copy (or the exit code).
            if outdir is not None:
                write_out(os.path.join(outdir, stem + ".out"), lines)
            try:
                write_out(os.path.join(os.path.dirname(path) or ".",
                                       stem + ".out"), lines)
            except PermissionError:
                if outdir is None:
                    raise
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
