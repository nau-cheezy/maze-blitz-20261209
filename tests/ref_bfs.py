#!/usr/bin/env python3
"""Plain deque BFS reference solver -- used only to cross-check main.py."""
import sys
from collections import deque


def solve_one(R, C, rows):
    sr = sc = er = ec = -1
    for r, row in enumerate(rows):
        j = row.find("S")
        if j >= 0:
            sr, sc = r, j
        j = row.find("E")
        if j >= 0:
            er, ec = r, j
    dist = [[-1] * C for _ in range(R)]
    q = deque([(sr, sc)])
    dist[sr][sc] = 0
    while q:
        r, c = q.popleft()
        if (r, c) == (er, ec):
            return dist[r][c]
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C and dist[nr][nc] < 0 \
                    and rows[nr][nc] != "#":
                dist[nr][nc] = dist[r][c] + 1
                q.append((nr, nc))
    return -1


def main():
    data = open(sys.argv[1], "rb").read().split()
    t = int(data[0])
    i = 1
    out = []
    for _ in range(t):
        R, C = int(data[i]), int(data[i + 1])
        i += 2
        rows = [x.decode() for x in data[i:i + R]]
        i += R
        out.append(str(solve_one(R, C, rows)))
    sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
