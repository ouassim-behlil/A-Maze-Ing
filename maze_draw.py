"""Terminal rendering helpers for mazes and solution overlays."""

from collections.abc import Sequence
from typing import Any, Optional
from mazegen.maze import MazeGenerator


def _maze_to_walls_matrix(maze: Any) -> list[list[int]]:
    """
    Convert supported maze inputs to a matrix of wall-bit integers.

    Supported inputs:
    - Maze instance (`maze.grid[y][x].walls`)
    - 2D matrix of wall-bit integers
    """
    if isinstance(maze, MazeGenerator):
        return [[cell.walls for cell in row] for row in maze.grid]

    if isinstance(maze, list) and maze and isinstance(maze[0], list):
        return [[int(cell) for cell in row] for row in maze]

    raise TypeError("maze must be a Maze instance or a 2D list of wall ints")


def _get_blank_cells(maze: Any) -> set[tuple[int, int]]:
    """Return 42-pattern cells as ``(row, col)`` coordinates.

    Args:
        maze: Maze source object.

    Returns:
        Set of row/col coordinates for cells marked as part of 42 pattern.
    """
    if not isinstance(maze, MazeGenerator):
        return set()

    blanks: set[tuple[int, int]] = set()
    for row_idx, row in enumerate(maze.grid):
        for col_idx, cell in enumerate(row):
            if getattr(cell, "is_42", False):
                blanks.add((row_idx, col_idx))
    return blanks


def draw_maze_terminal_filled(
    maze: MazeGenerator | list[list[int]],
    path: Optional[str | Sequence[tuple[int, int]]] = None,
    entry: Optional[tuple[int, int]] = None,
    exit: Optional[tuple[int, int]] = None,
) -> str:
    """Draw a maze as a filled-block terminal representation.

    Args:
        maze: Maze object or 2D matrix of wall-bit integers.
        path: Optional path as direction string or ``(x, y)`` coordinate list.
        entry: Optional entry marker as ``(row, col)``.
        exit: Optional exit marker as ``(row, col)``.

    Returns:
        Rendered multiline maze string.
    """

    walls = _maze_to_walls_matrix(maze)
    blank_cells = _get_blank_cells(maze)
    rows = len(walls)
    cols = len(walls[0]) if rows else 0

    if rows == 0 or cols == 0:
        return ""

    # Create a 2D grid
    # (each cell takes 4x2 characters: 1 for wall, 3 for space)
    height = rows * 2 + 1
    width = cols * 4 + 1
    grid = [[' ' for _ in range(width)] for _ in range(height)]

    # Draw walls
    for i in range(rows):
        for j in range(cols):
            cell_value = walls[i][j]
            # Cell position in grid
            y = i * 2
            x = j * 4

            # Check walls
            has_north = cell_value & 0x8
            has_south = cell_value & 0x4
            has_east = cell_value & 0x2
            has_west = cell_value & 0x1
            # Draw walls using █
            if has_north:
                for k in range(5):
                    grid[y][x + k] = '█'
            if has_south:
                for k in range(5):
                    grid[y + 2][x + k] = '█'
            if has_west:
                grid[y][x] = '█'
                grid[y + 1][x] = '█'
                grid[y + 2][x] = '█'
            if has_east:
                grid[y][x + 4] = '█'
                grid[y + 1][x + 4] = '█'
                grid[y + 2][x + 4] = '█'

    # Fill 42-pattern cells with a dedicated marker block.
    # (Caller can color this marker independently from normal walls.)
    for row, col in blank_cells:
        y = row * 2
        x = col * 4
        for yy in range(y, y + 3):
            for xx in range(x, x + 5):
                if 0 <= yy < height and 0 <= xx < width:
                    grid[yy][xx] = '▒'

    # ---- Draw solution path ----
    if path and entry:

        coords: list[tuple[int, int]] = []

        # Path as direction string (NSEW) with (row, col) entry.
        if isinstance(path, str):
            r, c = entry
            coords.append((r, c))
            for d in path:
                if d == 'N':
                    r -= 1
                elif d == 'S':
                    r += 1
                elif d == 'E':
                    c += 1
                elif d == 'W':
                    c -= 1
                coords.append((r, c))
        else:
            # Path as coordinate list from solver, expected as (x, y).
            coords = [(y, x) for x, y in path]

        # Draw path inside maze
        for r, c in coords:
            if not (0 <= r < rows and 0 <= c < cols):
                continue
            y = r * 2 + 1
            x = c * 4 + 2
            grid[y][x] = '•'

    # Add entry emoji 🚪 - replace 2 spaces since emoji takes 2 char widths
    if entry:
        row, col = entry
        if 0 <= row < rows and 0 <= col < cols:
            y = row * 2 + 1
            x = col * 4 + 1
            grid[y][x] = '🚪'
            grid[y][x + 1] = ''  # Remove next space to account for emoji width

    # Add exit emoji 🏁 - replace 2 spaces since emoji takes 2 char widths
    if exit:
        row, col = exit
        if 0 <= row < rows and 0 <= col < cols:
            y = row * 2 + 1
            x = col * 4 + 1
            grid[y][x] = '🏁'
            grid[y][x + 1] = ''  # Remove next space to account for emoji width

    # Convert grid to string
    return '\n'.join(''.join(row) for row in grid)


# Example usage
maze_data = """
b 9 a 9 a 9 a 9 a d 8 c c 8 c c a
3 3 3 3 3 3 5 6 5 a 5 c e 3 9 c 6
5 6 5 6 3 1 c a b 5 c a 9 6 7 9 a
9 c e 9 6 7 9 6 1 c a 3 5 8 c 6 3
1 c c 6 9 c 6 9 6 9 2 5 a 5 c a 3
3 d c 8 6 d a 3 9 6 5 e 3 d c 6 3
5 c a 1 a f 3 3 3 f f f 5 c c c 2
9 a 3 7 3 f 5 6 1 c e f 9 8 e 9 6
3 7 3 9 6 f f f 3 f f f 7 5 a 3 b
3 9 6 3 9 c a f 3 f d c 8 c 6 3 3
3 5 c 6 3 b 3 f 3 f f f 1 c a 3 3
3 9 c c 2 5 4 a 1 8 c a 3 b 5 6 3
3 3 9 a 5 c a 3 3 5 a 3 5 4 a 9 6
3 3 3 5 c a 3 7 3 9 6 1 e 9 6 5 a
1 6 5 c e 3 3 9 6 3 d 6 9 6 d 8 2
5 c a 9 c 2 3 3 b 5 c c 6 9 c 6 3
d c 4 6 d 6 5 4 4 c c c c 6 d c 6
"""

if __name__ == "__main__":
    # Draw maze with entry at (1,1) and exit at (10,5)
    maze_matrix = [
        [int(v, 16) for v in line.split()]
        for line in maze_data.strip().splitlines()
    ]
    path = (
        "SSENNESSENNESSSWSWWWSSEESSSWSEENNENNWNENEENENWWNNESENESESEESSE"
        "SSEEEESWS"
    )
    print(
        draw_maze_terminal_filled(
            maze_matrix,
            path=path,
            entry=(0, 0),
            exit=(8, 15),
        )
    )
    print("\nMaze visualization complete!")
    print("🚪 = Entry    🏁 = Exit")
