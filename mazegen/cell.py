"""Cell primitives and bit flags for maze wall representation."""

# Direction bit flags
N = 1 << 3  # 1000
S = 1 << 2  # 0100
E = 1 << 1  # 0010
W = 1 << 0  # 0001

ALL_WALLS = N | S | E | W

# (dx, dy, wall_on_current, wall_on_neighbor)
DIRS = (
    (0, -1, N, S),  # North
    (0,  1, S, N),  # South
    (1,  0, E, W),  # East
    (-1, 0, W, E),  # West
)


class Cell:
    """Represent a single maze cell.

    Attributes:
        walls: Bit-mask for present walls (N, S, E, W).
        visited: Traversal marker used by generation/solving algorithms.
        is_42: Flag indicating the cell belongs to the 42 pattern.
    """

    __slots__ = ("walls", "visited", "is_42")

    def __init__(self) -> None:
        """Initialize a cell with all walls present and default flags."""
        self.walls = ALL_WALLS
        self.visited = False
        self.is_42 = False
