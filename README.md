# 64-Maze Blitz — Fastest Python Solver

[![make.fun bounty](https://img.shields.io/badge/make.fun-bounty-7c5cff)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Shortest-path solver for batches of up to 64 mazes (max 120×120 each),
written in pure Python 3.13 with no dependencies. One line of output per
maze: the shortest 4-directional path length from `S` to `E`, or `-1`
when the goal is unreachable.

## How it works

Bitset BFS: each maze row is a single Python int used as a bit mask, so
one BFS level expands a whole row with a few C-level big-int ops
(shift / or / and). Only rows touching the current frontier are visited,
so long corridors cost almost nothing per level. A maze with no walls at
all is answered in O(1) with the Manhattan distance.

## Run it

```sh
# Batch mode (how the grader runs it): *.in in /input -> *.out in /output
python3 main.py

# One file via argv: writes <stem>.out next to the input
python3 main.py mazes.in

# Stdin -> stdout
python3 main.py < mazes.in
```

Input format: first line `T` (1..64), then per maze a line `R C`
(2..120) followed by `R` rows of `C` characters (`.`, `#`, `S`, `E`).

## Example

Input:

```
2
4 5
S.#..
..#..
.#..E
.....
3 3
S#E
###
...
```

Output:

```
8
-1
```

## License

MIT — see [LICENSE](LICENSE).
