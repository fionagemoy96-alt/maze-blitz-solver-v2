#!/usr/bin/env python3
"""64-Maze Blitz: bitboard bidirectional BFS solver.

The dev board's paid band is all bitboard BFS (28.3 ms for our cell-by-cell
bidirectional BFS against under 10 ms at the top), so this solver packs
each maze into one Python big integer: bit r*W+c is set when the cell is
free. A whole BFS frontier then expands with four shifts and masks in C,
instead of a Python loop per cell. Both searches expand one level at a
time, smaller frontier first; the first level that touches the other
side's visited set gives the exact shortest path.

Input: /input/<id>.in -> /output/<id>.out, or stdin -> stdout when there
is no /input directory. Format: T, then per maze H W and H rows over
'#', '.', 'S', 'E'. One answer per maze: fewest steps, or -1.
"""

import os
import sys

# '#' -> '0', everything else ('.', 'S', 'E') -> '1', for int(..., 2).
_TABLE = bytes(48 if i == 35 else 49 for i in range(256))


def solve_one(h, w, rows):
    """Exact shortest S->E step count for one maze, or -1."""
    grid = b"".join(rows)
    start = grid.find(83)
    goal = grid.find(69)
    if start < 0 or goal < 0:
        return -1
    if start == goal:
        return 0
    free = int(grid.translate(_TABLE), 2)
    if free.bit_count() * 100 < h * w * 52:
        return solve_cell(h, w, rows, start, goal)
    # Work in MSB-first indexing: cell i sits at bit n-1-i, neighbours are
    # still +-1 and +-w, only the column masks mirror.
    n = h * w
    start = n - 1 - start
    goal = n - 1 - goal
    col_last = ((1 << n) - 1) // ((1 << w) - 1) if w > 1 else (1 << h) - 1
    not_left = free & ~col_last
    not_right = free & ~(col_last << (w - 1))

    front_f = 1 << start
    front_b = 1 << goal
    seen_f = front_f
    seen_b = front_b
    depth = 0
    nl, nr, fr = not_left, not_right, free
    while front_f and front_b:
        depth += 1
        front_f = (((front_f << 1) & nl) | ((front_f >> 1) & nr)
                   | (front_f << w) | (front_f >> w)) & fr & ~seen_f
        if front_f & seen_b:
            return depth + depth - 1
        seen_f |= front_f
        if not front_f:
            break
        front_b = (((front_b << 1) & nl) | ((front_b >> 1) & nr)
                   | (front_b << w) | (front_b >> w)) & fr & ~seen_b
        if front_b & seen_f:
            return depth + depth
        seen_b |= front_b
    return -1

def solve_cell(h, w, rows, start, goal):
    """Cell bidirectional BFS for sparse mazes with long corridors, where
    whole-frontier bitboard levels pay big-int cost for one or two cells."""
    grid = b"".join(rows)
    dist = [0] * (h * w)
    dist[start] = 1
    dist[goal] = -1
    front_f = [start]
    front_b = [goal]
    depth_f = depth_b = 0
    while front_f and front_b:
        if len(front_f) <= len(front_b):
            depth_f += 1
            nxt = []
            for u in front_f:
                r, c = divmod(u, w)
                for v in ((u - w) if r else -1, (u + w) if r < h - 1 else -1,
                          (u - 1) if c else -1, (u + 1) if c < w - 1 else -1):
                    if v >= 0 and grid[v] != 35:
                        d = dist[v]
                        if d < 0:
                            return depth_f - d - 1
                        if d == 0:
                            dist[v] = depth_f + 1
                            nxt.append(v)
            front_f = nxt
        else:
            depth_b += 1
            nxt = []
            for u in front_b:
                r, c = divmod(u, w)
                for v in ((u - w) if r else -1, (u + w) if r < h - 1 else -1,
                          (u - 1) if c else -1, (u + 1) if c < w - 1 else -1):
                    if v >= 0 and grid[v] != 35:
                        d = dist[v]
                        if d > 0:
                            return depth_b + d - 1
                        if d == 0:
                            dist[v] = -(depth_b + 1)
                            nxt.append(v)
            front_b = nxt
    return -1


def solve_batch(data):
    """Solve every maze in one input blob; return the output text."""
    toks = data.split()
    if not toks:
        return ""
    t = int(toks[0])
    pos = 1
    out = []
    for _ in range(t):
        h = int(toks[pos])
        w = int(toks[pos + 1])
        pos += 2
        rows = toks[pos:pos + h]
        pos += h
        out.append(str(solve_one(h, w, rows)))
    return "\n".join(out) + "\n"


def main():
    if os.path.isdir("/input"):
        os.makedirs("/output", exist_ok=True)
        for name in sorted(os.listdir("/input")):
            if not name.endswith(".in"):
                continue
            with open(os.path.join("/input", name), "rb") as fh:
                data = fh.read()
            with open(os.path.join("/output", name[:-3] + ".out"), "w") as fh:
                fh.write(solve_batch(data))
    else:
        sys.stdout.write(solve_batch(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
