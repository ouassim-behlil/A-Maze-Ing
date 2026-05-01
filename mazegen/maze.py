"""Maze generation and solving algorithms based on grid cell walls."""

import random
from .cell import Cell as _Cell, DIRS as _DIRS, ALL_WALLS as _ALL_WALLS
from collections import deque
from typing import Optional, Union

SeedType = Union[int, float, str, bytes, bytearray]

__all__ = ["MazeGenerator"]


class MazeGenerator():
    """Maze model with generation and solving operations.

    Attributes:
        width: Number of horizontal cells.
        height: Number of vertical cells.
        num_cells: Total number of cells in the maze grid.
        entry: ``(x, y)`` start coordinate.
        exit: ``(x, y)`` target coordinate.
        grid: 2D matrix of :class:`Cell` instances.
        seed: Optional random seed.
        perfect: Whether the maze should remain perfect.
    """

    def __init__(self, width: int, height: int, entry: tuple[int, int],
                 exit: tuple[int, int],
                 seed: Optional[SeedType],
                 perfect: bool = True) -> None:
        """Initialize maze dimensions, endpoints, and generation settings.

        Args:
            width: Maze width in cells.
            height: Maze height in cells.
            entry: Entry coordinate as ``(x, y)``.
            exit: Exit coordinate as ``(x, y)``.
            seed: Optional seed for deterministic randomness.
            perfect: ``True`` for perfect mazes, else imperfect allowed.
        """
        self.width = width
        self.height = height
        self.num_cells = width * height
        self.entry = entry
        self.exit = exit
        self.grid = [[_Cell() for _ in range(width)] for _ in range(height)]
        self.seed = seed
        self.perfect = perfect
        self._rng = random.Random(self.seed)

    def in_bounds(self, x: int, y: int) -> bool:
        """Return whether an ``(x, y)`` coordinate is inside the grid."""
        return 0 <= x < self.width and 0 <= y < self.height

    def unvisited_neighbors(self, x: int, y: int) -> list[tuple[int, int]]:
        """Return all valid unvisited neighbors of a cell.

        Args:
            x: Cell x-coordinate.
            y: Cell y-coordinate.

        Returns:
            List of neighboring ``(x, y)`` coordinates.
        """
        neighbors = []
        for dx, dy, _, _ in _DIRS:
            nx, ny = x + dx, y + dy
            if (
                self.in_bounds(nx, ny)
                and not self.grid[ny][nx].visited
                and not self.grid[ny][nx].is_42
            ):
                neighbors.append((nx, ny))
        return neighbors

    def random_unvisited_neighbor(self, x: int, y: int) -> tuple[int, int]:
        """Return one random unvisited neighbor for a given cell.

        Raises:
            ValueError: If there are no unvisited neighbors.
        """
        neighbors = self.unvisited_neighbors(x, y)
        if not neighbors:
            raise ValueError("No unvisited neighbors")
        return self._rng.choice(neighbors)

    def remove_wall(self, x: int, y: int, nx: int, ny: int) -> None:
        """Remove the wall between two adjacent cells.

        Args:
            x: Current cell x-coordinate.
            y: Current cell y-coordinate.
            nx: Neighbor x-coordinate.
            ny: Neighbor y-coordinate.

        Raises:
            ValueError: If the cells are not adjacent.
        """
        dx = nx - x
        dy = ny - y

        for ddx, ddy, w1, w2 in _DIRS:
            if (dx == ddx and dy == ddy):
                self.grid[y][x].walls &= ~w1
                self.grid[ny][nx].walls &= ~w2
                return

        raise ValueError("Cells are not adjacent")

    def is_wall_open(self, cell: tuple[int, int], direction: int) -> bool:
        """Return whether movement is open from a cell toward a direction.

        Args:
            cell: Source coordinate as ``(x, y)``.
            direction: Direction bit to test.

        Returns:
            ``True`` when the corresponding wall is open.
        """
        x, y = cell
        return (self.grid[y][x].walls & direction) == 0

    def draw_42(self) -> None:
        """Mark cells forming the centered 42 pattern, when size allows."""
        if self.width < 17 or self.height < 15:
            print("To draw the 42 pattern the height > 15 and the width > 17.")
            return
        FOUR = [
            (0, 0), (1, 0), (2, 0),
            (2, 1), (2, 2),
            (3, 2), (4, 2),
        ]
        TWO = [
            (0, 0), (0, 1), (0, 2),
            (1, 2), (2, 2),
            (2, 1), (2, 0),
            (3, 0),
            (4, 0), (4, 1), (4, 2),
        ]
        base_row = (self.height - 5) // 2
        base_col = (self.width - 7) // 2

        # draw the 4
        for dr, dc in FOUR:
            self.grid[base_row + dr][base_col + dc].is_42 = True

        # draw the 2
        for dr, dc in TWO:
            self.grid[base_row + dr][base_col + dc + 4].is_42 = True

    def generate_perfect_DFS(self, perfect: bool = True) -> None:
        """Generate a maze using depth-first search with backtracking.

        Args:
            perfect: If ``False``, introduces extra openings after DFS.
        """

        stack = []
        cur_x = self.entry[0]
        cur_y = self.entry[1]
        self.grid[cur_y][cur_x].visited = True

        while True:
            neighbors_cells = self.unvisited_neighbors(cur_x, cur_y)
            if neighbors_cells:
                slc_cell = self._rng.choice(neighbors_cells)
                stack.append((cur_x, cur_y))
                self.remove_wall(cur_x, cur_y, slc_cell[0], slc_cell[1])
                cur_x, cur_y = slc_cell[0], slc_cell[1]
                self.grid[cur_y][cur_x].visited = True
            elif stack:
                cur_x, cur_y = stack.pop()
            else:
                break
        if not perfect:
            self.make_imperfect()

    def creates_3x3_open(self, x: int, y: int) -> int:
        """Check whether surrounding area forms a fully open 3x3 block.

        Args:
            x: Center x-coordinate.
            y: Center y-coordinate.

        Returns:
            Boolean-like value indicating whether all nine cells are open.
        """

        # verify the 3x3 square is inside the maze
        for dy in range(-1, 2):
            for dx in range(-1, 2):
                if not self.in_bounds(x + dx, y + dy):
                    return False

        open_cells = 0

        for dy in range(-1, 2):
            for dx in range(-1, 2):
                cx = x + dx
                cy = y + dy

                cell = self.grid[cy][cx]

                # cell is open if at least one wall is removed
                if cell.walls != _ALL_WALLS:
                    open_cells += 1

        return open_cells == 9

    def make_imperfect(self, attempts: int = 200) -> None:
        """Carve additional passages to introduce loops.

        Args:
            attempts: Number of random wall-removal attempts.
        """

        for _ in range(attempts):

            x = self._rng.randint(0, self.width - 1)
            y = self._rng.randint(0, self.height - 1)

            # Never alter walls for cells that are part of the 42 pattern
            if self.grid[y][x].is_42:
                continue

            neighbors = []

            for dx, dy, direction, _ in _DIRS:
                nx = x + dx
                ny = y + dy

                if self.in_bounds(nx, ny) and not self.grid[ny][nx].is_42:
                    neighbors.append((nx, ny, direction))

            if not neighbors:
                continue

            nx, ny, direction = self._rng.choice(neighbors)

            # skip if wall already removed (coordinates are (x, y))
            if self.is_wall_open((x, y), direction):
                continue

            # avoid 3x3 open area
            if self.creates_3x3_open(x, y):
                continue

            self.remove_wall(x, y, nx, ny)

    def reset_maze(self) -> None:
        """Reset visitation flags and restore all walls for every cell."""
        for row in self.grid:
            for cell in row:
                cell.visited = False
                cell.walls = 0xF   # restore all walls

    def make_cells_univisited(self) -> None:
        """Clear the ``visited`` flag on every cell in the grid."""

        for row in self.grid:
            for cell in row:
                cell.visited = False

    def solve_maze(self) -> list[tuple[int, int]]:
        """Solve the maze from entry to exit using breadth-first search.

        Returns:
            A coordinate path from entry to exit, or an empty list if none.
        """

        self.make_cells_univisited()
        solve: dict[tuple[int, int], Union[tuple[int, int] | None]] = {}

        # Use (x, y) coordinates consistently
        queue = deque([self.entry])
        sx, sy = self.entry
        self.grid[sy][sx].visited = True

        solve[self.entry] = None
        while queue:
            current = queue.popleft()  # (x, y)

            if current == self.exit:
                break

            for dx, dy, d, _ in _DIRS:
                nx = current[0] + dx
                ny = current[1] + dy
                if (
                    self.in_bounds(nx, ny)
                    and self.is_wall_open(current, d)
                    and not self.grid[ny][nx].visited
                ):
                    self.grid[ny][nx].visited = True
                    queue.append((nx, ny))
                    solve[(nx, ny)] = current

        # If exit not reached, return empty path
        if self.exit not in solve:
            return []

        path: list[tuple[int, int]] = []
        parent: tuple[int, int] | None = self.exit
        while parent is not None:
            path.append(parent)
            parent = solve.get(parent)
        path.reverse()
        return path

    def print_solution(self, path: list[tuple[int, int]]) -> None:
        """Print compact ``NSEW`` directions for a coordinate path.

        Args:
            path: Ordered list of ``(x, y)`` path coordinates.
        """
        if not path:
            return
        _dir_map = {(dx, dy): label for dx, dy, _, label in _DIRS}
        for (x1, y1), (x2, y2) in zip(path, path[1:]):
            print(_dir_map[(x2 - x1, y2 - y1)], end='')
        print()

    def get_solution_directions(self, path: list[tuple[int, int]]) -> str | None:
        """Print compact ``NSEW`` directions for a coordinate path.

        Args:
            path: Ordered list of ``(x, y)`` path coordinates.
           
        Returns:
            sequence of directions for thz path
        """
        if not path:
            return None
        _dir_map = {(dx, dy): label for dx, dy, _, label in _DIRS}
        directions_path = ''
        for (x1, y1), (x2, y2) in zip(path, path[1:]):
            directions_path += _dir_map[(x2 - x1, y2 - y1)]
        return directions_path


if __name__ == "__main__":
    entry = (0, 0)
    exit = (4, 10)
    maze = MazeGenerator(17, 17, entry, exit, 42)
    maze.draw_42()
    maze.generate_perfect_DFS()

    for row in maze.grid:
        for col in row:
            print(format(col.walls, "x"), end=" ")
        print()
    print("*"*35)
    #     print()
    path = maze.solve_maze()
    maze.print_solution(path)
