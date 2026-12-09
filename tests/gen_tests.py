#!/usr/bin/env python3
"""Generate self-made test batches for maze-blitz (seeded, reproducible)."""
import random
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def write_batch(name, mazes):
    with open(os.path.join(HERE, name), "w") as f:
        f.write(f"{len(mazes)}\n")
        for R, C, rows in mazes:
            f.write(f"{R} {C}\n")
            f.write("\n".join(rows) + "\n")


def rand_maze(rng, R, C, density):
    grid = [["#"] * C for _ in range(R)]
    for r in range(R):
        for c in range(C):
            if rng.random() > density:
                grid[r][c] = "."
    sr, sc = rng.randrange(R), rng.randrange(C)
    er, ec = rng.randrange(R), rng.randrange(C)
    while (er, ec) == (sr, sc):
        er, ec = rng.randrange(R), rng.randrange(C)
    grid[sr][sc] = "S"
    grid[er][ec] = "E"
    return R, C, ["".join(row) for row in grid]


def snake_maze(R, C):
    """Serpentine 1-wide path: worst case for BFS level count."""
    grid = [["#"] * C for _ in range(R)]
    for r in range(R):
        if r % 2 == 0:
            grid[r] = ["."] * C
        else:
            grid[r][C - 1 if r % 4 == 1 else 0] = "."
    grid[0][0] = "S"
    grid[R - 1][0] = "E"
    return R, C, ["".join(row) for row in grid]


def main():
    rng = random.Random(20261209)

    # 1. Public sample from the bounty statement.
    write_batch("sample.in", [
        (4, 5, ["S.#..", "..#..", ".#..E", "....."]),
        (3, 3, ["S#E", "###", "..."]),
    ])

    # 2. 64 random mazes, mixed sizes and densities.
    mazes = []
    for _ in range(64):
        R = rng.choice([2, 3, 5, 10, 30, 60, 120])
        C = rng.choice([2, 3, 5, 10, 30, 60, 120])
        mazes.append(rand_maze(rng, R, C, rng.choice([0.1, 0.2, 0.3, 0.45])))
    write_batch("random64.in", mazes)

    # 3. 17 fully open 120x120 mazes (Manhattan fast path).
    write_batch("open17.in", [
        (120, 120, ["S" + "." * 119] + ["." * 120] * 118 + ["." * 119 + "E"])
        for _ in range(17)
    ])

    # 4. Single serpentine 120x120 (longest path).
    write_batch("snake1.in", [snake_maze(120, 120)])

    # 5. 17 serpentine 120x120 = 244,800 cells, near the 250k cap.
    write_batch("snake17.in", [snake_maze(120, 120) for _ in range(17)])

    # 6. Stress: 64 random 120x120 mazes (921,600 cells, above the cap).
    write_batch("big64.in", [rand_maze(rng, 120, 120, 0.25) for _ in range(64)])

    # 7. Unreachable goals (E walled off) + tiny mazes.
    write_batch("edge.in", [
        (2, 2, ["S#", "#E"]),
        (2, 2, ["SE", ".."]),
        (2, 3, ["S.E", "..."]),
        (5, 5, ["S....", "#####", ".....", "#####", "....E"]),
        (120, 120, ["S" + "#" * 119] + ["#" * 120] * 118 + ["#" * 119 + "E"]),
    ])


if __name__ == "__main__":
    main()
    print("tests written")
