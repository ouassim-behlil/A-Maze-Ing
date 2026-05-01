# mazegen package

`mazegen` provides the core maze model and algorithms used by the project.

## What it contains
- `MazeGenerator`: main class to build, generate, and solve mazes.
- `Cell` internals with bit-flag wall representation.

Exported API:
- `from mazegen import MazeGenerator`

## Coordinate system
Coordinates are always `(x, y)`:
- `x`: column (left → right)
- `y`: row (top → bottom)

## Quick start
```python
from mazegen import MazeGenerator

entry = (0, 0)
exit_pt = (9, 9)

maze = MazeGenerator(
    width=10,
    height=10,
    entry=entry,
    exit=exit_pt,
    seed=42,
)

# Optional: mark the centered "42" pattern when dimensions allow.
maze.draw_42()

# Generate a perfect maze (single-path property)
maze.generate_perfect_DFS(perfect=True)

# Solve from entry to exit
path = maze.solve_maze()
print(path)  # list[(x, y)]
```

## Main methods
### `MazeGenerator(width, height, entry, exit, seed, perfect=True)`
Create a new maze instance.

### `generate_perfect_DFS(perfect=True)`
Generate maze topology using DFS backtracking.
- `perfect=True`: keep perfect maze.
- `perfect=False`: adds imperfections (loops).

### `make_imperfect(attempts=200)`
Add extra openings to make loops.

### `solve_maze()`
Return solved path as ordered coordinates from entry to exit.
Returns empty list if no path is found.

### `draw_42()`
Marks cells in a centered `42` pattern (if maze is large enough).

## Wall encoding
Each cell stores walls as bit flags:
- `N = 8`
- `S = 4`
- `E = 2`
- `W = 1`

A cell with all walls is `15` (`0xF`).

## Exporting grid manually
```python
for row in maze.grid:
    print(''.join(format(cell.walls, 'x') for cell in row))
```

## Notes
- If you need deterministic generation, always pass a `seed`.
- Call `solve_maze()` after generation.
- Avoid choosing entry/exit inside the `42` pattern when enabled.
