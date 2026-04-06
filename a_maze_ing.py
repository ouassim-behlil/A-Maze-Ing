"""Command-line interface for maze generation and interactive display.

This module handles config loading, maze generation, terminal rendering,
output serialization, and the runtime menu loop.
"""

from parser import Parser
from mazegen.maze import MazeGenerator
from maze_draw import draw_maze_terminal_filled
import os
import random
from typing import Optional
import sys

ConfigDict = dict[str, str]

DEFAULT_SEED = 42
_WALL_COLORS = [
    '\033[97m',  # white
    '\033[96m',  # cyan
    '\033[95m',  # magenta
    '\033[93m',  # yellow
    '\033[92m',  # green
]
_RESET = '\033[0m'


def parse_point(s: str) -> tuple[int, int]:
    """Parse a comma-separated coordinate string.

    Args:
        s: Coordinate text formatted as ``"x,y"``.

    Returns:
        Tuple containing ``(x, y)`` integers.
    """
    x, y = map(int, s.split(","))
    return (x, y)


def path_to_dirs(path: list[tuple[int, int]]) -> str:
    """Convert a coordinate path into cardinal direction steps.

    Args:
        path: Ordered coordinate list in ``(x, y)`` format.

    Returns:
        Direction string using ``N``, ``S``, ``E``, and ``W``.
    """
    if not path:
        return ""
    dirs = []
    cur = path[0]
    for nx, ny in path[1:]:
        if ny < cur[1]:
            dirs.append('N')
        elif ny > cur[1]:
            dirs.append('S')
        elif nx > cur[0]:
            dirs.append('E')
        elif nx < cur[0]:
            dirs.append('W')
        cur = (nx, ny)
    return ''.join(dirs)


def colorize_walls(viz: str, color: str) -> str:
    """Apply ANSI wall coloring to a rendered maze string.

    Args:
        viz: Raw rendered maze text.
        color: ANSI color code for normal walls.

    Returns:
        Colored maze string with highlighted wall glyphs.
    """
    white = '\033[97m'
    viz = viz.replace('▒', f'{white}█{_RESET}')
    return viz.replace('█', f'{color}█{_RESET}')


def render_current_maze(maze: MazeGenerator, show_path: bool,
                        color: str) -> str:
    """Render the current maze snapshot for display.

    Args:
        maze: Maze instance to render.
        show_path: Whether to overlay the solved path.
        color: ANSI color code for walls.

    Returns:
        Colored multiline maze representation.
    """
    path = maze.solve_maze() if show_path else None
    viz = draw_maze_terminal_filled(
        maze,
        path=path,
        entry=(maze.entry[1], maze.entry[0]),
        exit=(maze.exit[1], maze.exit[0]),
    )
    return colorize_walls(viz, color)


def write_generation_output(maze: MazeGenerator, out_path: str) -> None:
    """Write maze grid and metadata to the configured output file.

    The file format is:
        maze grid lines
        blank line
        entry line
        exit line
        path directions line

    Args:
        maze: Generated maze instance.
        out_path: Output file path.
    """
    path = maze.solve_maze()
    path_dirs = path_to_dirs(path)

    with open(out_path, 'w') as f:
        for row in maze.grid:
            f.write(''.join(format(cell.walls, 'x') for cell in row) + '\n')

        f.write('\n')
        f.write(f'{maze.entry[0]},{maze.entry[1]}\n')
        f.write(f'{maze.exit[0]},{maze.exit[1]}\n')
        f.write(f'{path_dirs}\n')


def generate(config: ConfigDict,
             seed_override: Optional[int] = None,
             show_visualization: bool = True) -> MazeGenerator:
    """Generate a maze from config and optionally print it.

    Args:
        config: Parsed configuration dictionary.
        seed_override: Optional seed overriding config seed.
        show_visualization: Whether to print the maze after generation.

    Returns:
        Generated ``MazeGenerator`` instance.

    Raises:
        ValueError: If configuration values are invalid.
    """
    width = int(config['width'])
    height = int(config['height'])
    entry = parse_point(str(config['entry']))
    exit = parse_point(str(config['exit']))
    seed = seed_override
    if seed is None:
        seed = int(config['seed']) if 'seed' in config else None
    perfect = True if config['perfect'] == 'True' else False

    if entry == exit:
        raise ValueError(
            "Error: the exit and the entry should not be the same.")
    if height > 50 or width > 50:
        raise ValueError("Error: the max value of height and width is 50.")

    elif height < 4 or width < 4:
        raise ValueError(
            "Error: the min value of height and width is 4.")

    m = MazeGenerator(width, height, entry, exit, seed)

    m.draw_42()
    if m.grid[entry[1]][entry[0]].is_42 or m.grid[exit[1]][exit[0]].is_42:
        raise ValueError(
            "Error: the exit and the entry should not be in the pattern 42.")
    m.generate_perfect_DFS()
    if not perfect:
        m.make_imperfect()

    if not os.path.isdir("output"):
        os.mkdir("output")

    out = config['output_file']
    out_path = "output/" + out
    write_generation_output(m, out_path)

    print(f"Generated maze written to output/{out}")
    if seed is not None:
        print(f"Seed used: {seed}")

    if show_visualization:
        # And print a visual representation
        maze_matrix = [[cell.walls for cell in row] for row in m.grid]
        try:
            viz = draw_maze_terminal_filled(maze_matrix,
                                            entry=(entry[1], entry[0]),
                                            exit=(exit[1], exit[0]))
            print(viz)
        except Exception as e:
            print('Visualization failed:', e)
    return m


def solve(maze: MazeGenerator) -> None:
    """Solve a maze and print it with the path overlay.

    Args:
        maze: Maze instance to solve and render.
    """

    path = maze.solve_maze()
    if not path:
        print("No path found")
        return

    # draw visualization (maze_draw expects entry/exit as (row,col) => (y,x))
    viz = draw_maze_terminal_filled(
        maze,
        path=path,
        entry=(maze.entry[1], maze.entry[0]),
        exit=(maze.exit[1], maze.exit[0]),
    )
    print(viz)


def load_config() -> ConfigDict:
    """Load and validate config from the CLI argument.

    Returns:
        Validated configuration dictionary.

    Raises:
        ValueError: If config parsing/validation fails.
    """

    if len(sys.argv) > 2:
        print("Error: Only the config.txt argument is allowed.")
        exit()
    try:
        file_name = sys.argv[1]
    except IndexError:
        print("Error: File name is missing.")
        exit()
    # print(file_name)
    p = Parser(file_name)
    ok, cfg = p.validation_pipeline()
    if not ok or cfg is None:
        raise ValueError('Config invalid')
    return cfg


def main() -> None:
    """Run startup generation and interactive menu loop.

    The function loads config, generates one maze, renders it, then offers
    menu actions for regeneration, path visibility, color rotation, and quit.
    """
    cfg = load_config()
    seed_stream = None
    base_seed = int(cfg['seed']) if 'seed' in cfg else DEFAULT_SEED
    seed_stream = random.Random(base_seed)
    maze = generate(cfg, seed_override=base_seed, show_visualization=False)
    show_path = False
    color_idx = 0

    while True:
        print()
        print(render_current_maze(maze, show_path, _WALL_COLORS[color_idx]))
        print('\n=== A-Maze-ing ===')
        print('1) Re-generate a new maze')
        print('2) Show/Hide path from entry to exit')
        print('3) Rotate maze colors')
        print('4) Quit')
        choice = input('Choice? (1-4): ').strip()

        if choice == '1':
            if show_path:
                show_path = not show_path
            seed_to_use = seed_stream.randrange(0, 2**32)
            maze = generate(cfg, seed_override=seed_to_use,
                            show_visualization=False)
        elif choice == '2':
            show_path = not show_path
        elif choice == '3':
            color_idx = (color_idx + 1) % len(_WALL_COLORS)
        elif choice == '4':
            print('Goodbye')
            break
        else:
            print('Invalid choice. Please enter 1-4.')


if __name__ == '__main__':
    try:
        main()
    except (KeyboardInterrupt, Exception) as e:
        print(e)
        exit()
