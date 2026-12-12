[![make.fun bounty Maze Blitz](https://img.shields.io/badge/make.fun-bounty_Maze_Blitz-blue)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

**make.fun bounty:** [Maze Blitz - Fastest Python Solver Wins](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

# 64-Maze Blitz solver v2

Bitboard bidirectional BFS: each maze packed into one big integer, whole
frontiers expand with shifts and column masks. Sparse long-corridor mazes
(free cells under 52%) route to a cell bidirectional BFS instead. Exact
shortest path or -1, batches via /input -> /output or stdin -> stdout.

Verified: 3/3 public examples byte-for-byte, matches the previous solver
on 7 stress batches, 3000-maze random fuzz against brute-force BFS.
Local wall total over practice + 7 stress batches: 478 ms vs 544 ms for
the previous entry; practice batch 8.3 ms in-process.
