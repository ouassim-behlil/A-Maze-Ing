*This project has been created as part of the 42 curriculum by sbelcadi, obehlil.*

# A-Maze-ing

## Description
A-Maze-ing is a Python project that generates and displays mazes in the terminal, then lets the user interact with them through a menu.

### Goal
- Generate a valid maze from a config file.
- Support perfect and imperfect generation modes.
- Solve the maze from entry to exit.
- Display maze, entry, exit, and optional path in terminal.
- Save each generated maze to an output file with metadata.

### Project overview
- `a_maze_ing.py`: main flow, interactive menu, output writing.
- `parser.py`: config parsing and validation pipeline.
- `mazegen/maze.py`: maze structure, generation and solving algorithms.
- `mazegen/cell.py`: wall bit flags and direction data.
- `maze_draw.py`: terminal drawing logic.

## Instructions

### Prerequisites
- Python 3.10+
- `make`
- Poetry (installed by Makefile)

### Install
```bash
make install
```

### Run
```bash
make run
```

Equivalent command:
```bash
poetry run python a_maze_ing.py config.txt
```

### Runtime behavior
At startup, the app loads config, generates one maze, displays it, then shows the interactive menu:
1. Re-generate a new maze
2. Show/Hide path from entry to exit
3. Rotate maze colors
4. Quit

### Output file format
For each generation, `output/<output_file>` is overwritten with:
1. Maze grid (hex value per cell, one row per line)
2. Blank line
3. `entry=x,y`
4. `exit=x,y`
5. `path=<NSEW...>`

## Config file structure and format
Default file used by run target: `config.txt`

Required keys:
- `WIDTH`
- `HEIGHT`
- `ENTRY`
- `EXIT`
- `OUTPUT_FILE`
- `PERFECT`

Optional key:
- `SEED`

Format rules:
- One key-value per line: `KEY=VALUE`
- Empty lines and comment lines (`# ...`) are ignored
- `ENTRY` and `EXIT` format is `x,y`
- `PERFECT` must be exactly `True` or `False`
- Width/height must be positive integers (and pass runtime constraints)

Example:
```txt
WIDTH=17
HEIGHT=17
ENTRY=0,0
EXIT=16,16
OUTPUT_FILE=maze.txt
PERFECT=True
SEED=42
```

## Maze generation algorithm
Chosen algorithm: **Depth-First Search (DFS) backtracker** (stack-based).

How it works:
- Start from entry cell.
- Repeatedly choose a random unvisited neighbor.
- Remove the wall between current and chosen neighbor.
- Backtrack using stack when blocked.
- Continue until all reachable cells are visited.

For imperfect mode, additional openings are introduced after perfect generation.

## Why this algorithm
- Simple to implement and debug.
- Fast enough for project constraints.
- Produces clear maze structure and good visual results.
- Deterministic when a seed is provided.

## Reusable code and how
- `Parser` (`parser.py`): reusable config validator for key/value files.
- `MazeGenerator` (`mazegen/maze.py`): reusable maze grid model, generation and solver methods.
- `draw_maze_terminal_filled()` (`maze_draw.py`): reusable terminal renderer for either maze object or wall matrix.
- Output writing logic (`a_maze_ing.py`): reusable export format (`grid + entry/exit/path`).

## Team and project management

### Roles
Single-member project:
- `sbelcadi`: parsing and config, maze implementation, 42 pattern, package building.
- `obhelil`: maze rendering, maze solving, testing, documentation.

### Planning and evolution
Initial plan:
1. Build maze model and generation.
2. Add solving.
3. Add parsing and config execution.
4. Add rendering.
5. Add UX/menu improvements.

Evolution during project:
- Menu expanded (regenerate, path toggle, color rotation).
- Output format extended with entry/exit/path metadata.
- 42-specific rendering behavior adjusted.

### What worked well
- Clear module separation.
- Seeded generation reproducibility.
- Interactive loop for quick validation.

### What can be improved
- Add unit tests for parser/solver edge cases.
- Add additional generation algorithms.
- Improve renderer customization and portability.

### Tools used
- Python 3.10
- Poetry
- Make
- VS Code
- Git/GitHub

## Advanced features
- Interactive terminal menu.
- Show/hide solved path.
- Wall color rotation.
- Seed-driven deterministic generation.
- 42 cell rendering customization.

## Resources
Classic references:
- DFS overview: https://www.geeksforgeeks.org/dsa/depth-first-search-or-dfs-for-a-graph/
- BFS overview: https://www.geeksforgeeks.org/dsa/breadth-first-search-or-bfs-for-a-graph/
- Maze algorithms recap: https://weblog.jamisbuck.org/2011/2/7/maze-generation-algorithm-recap
- Python docs: https://docs.python.org/3/

### AI usage disclosure
AI assistance was used for:
- Menu flow refactoring suggestions.
- README structure and wording.
- Minor non-critical cleanup suggestions.

Algorithm understanding, implementation decisions, integration, and validation were done manually.


