"""Terminal rendering helpers for mazes and solution overlays."""

from collections.abc import Sequence
from typing import Any, Optional
from mazegen.maze import MazeGenerator


def _maze_to_walls_matrix(maze: "MazeGenerator") -> list[list[int]]:
    """
    Convert supported maze input to a matrix of wall-bit integers.

    Supported inputs:
    - Maze instance (`maze.grid[y][x].walls`)
    """
    if isinstance(maze, MazeGenerator):
        return [[cell.walls for cell in row] for row in maze.grid]

    raise TypeError("maze must be a Maze instance")


def _get_blank_cells(maze: "MazeGenerator") -> set[tuple[int, int]]:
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
    maze: "MazeGenerator",
    show_path: bool = False
) -> str:
    """Draw a maze as a filled-block terminal representation.

    Args:
        maze: Maze object or 2D matrix of wall-bit integers.
        show_path: if True, show the solution path.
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
                for k in range(3):
                    grid[y + k][x] = '█'
            if has_east:
                for k in range(3):
                    grid[y + k][x + 4] = '█'

    # Fill 42-pattern cells with a dedicated marker block.
    # (Caller can color this marker independently from normal walls.)
    for row, col in blank_cells:
        y = row * 2
        x = col * 4
        for yy in range(y, y + 3):
            for xx in range(x, x + 5):
                if 0 <= yy < height and 0 <= xx < width:
                    grid[yy][xx] = '▒'

    # ---- get solution path ----
    path: list[tuple[int, int]] = maze.solve_maze()
    if not path:
        return ''

    # Draw path inside maze
    if show_path:
        for cx, cy in path:
            if not (0 <= cx < cols and 0 <= cy < rows):
                continue
            y = cy * 2 + 1
            x = cx * 4 + 2
            grid[y][x] = '•'

    # Add entry emoji 🚪 - replace 2 spaces since emoji takes 2 char widths
    ex, ey = maze.entry
    if 0 <= ex < cols and 0 <= ey < rows:
        y = ey * 2 + 1
        x = ex * 4 + 1
        grid[y][x] = '🚪'
        grid[y][x + 1] = ''  # Remove next space to account for emoji width

    # Add exit emoji 🏁 - replace 2 spaces since emoji takes 2 char widths
    ex, ey = maze.exit
    if 0 <= ex < cols and 0 <= ey < rows:
        y = ey * 2 + 1
        x = ex * 4 + 1
        grid[y][x] = '🏁'
        grid[y][x + 1] = ''  # Remove next space to account for emoji width

    # Convert grid to string
    return '\n'.join(''.join(row) for row in grid)
