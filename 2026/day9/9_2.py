import argparse
from collections import deque
from enum import StrEnum
from pathlib import Path
from pprint import pprint
from typing import List, Tuple


class Tiles(StrEnum):
    OBSTRUCTION = "#"
    DAMAGED = "."
    VERTICAL = "|"
    HORIZONTAL = "-"
    CORNER_DOWN_RIGHT = "F"
    CORNER_DOWN_LEFT = "7"
    CORNER_UP_RIGHT = "L"
    CORNER_UP_LEFT = "J"


# True where a tile has an opening in the given (dy, dx) direction.
connections = {
    tile: {
        direction: direction in openings
        for direction in ((-1, 0), (1, 0), (0, 1), (0, -1))
    }
    for tile, openings in {
        Tiles.OBSTRUCTION: set(),
        Tiles.DAMAGED: set(),
        Tiles.VERTICAL: {(-1, 0), (1, 0)},
        Tiles.HORIZONTAL: {(0, -1), (0, 1)},
        Tiles.CORNER_DOWN_RIGHT: {(1, 0), (0, 1)},
        Tiles.CORNER_DOWN_LEFT: {(1, 0), (0, -1)},
        Tiles.CORNER_UP_RIGHT: {(-1, 0), (0, 1)},
        Tiles.CORNER_UP_LEFT: {(-1, 0), (0, -1)},
    }.items()
}


# Keys are (dy, dx) from this tile to its neighbor. Positive dy is down.
allowed_to_place = {
    Tiles.OBSTRUCTION: {
        (-1, 0): {Tiles.CORNER_UP_RIGHT, Tiles.CORNER_UP_LEFT, Tiles.HORIZONTAL},
        (1, 0): {Tiles.CORNER_DOWN_RIGHT, Tiles.CORNER_DOWN_LEFT, Tiles.HORIZONTAL},
        (0, 1): {Tiles.CORNER_DOWN_RIGHT, Tiles.CORNER_UP_RIGHT, Tiles.VERTICAL},
        (0, -1): {Tiles.CORNER_DOWN_LEFT, Tiles.CORNER_UP_LEFT, Tiles.VERTICAL},
    },
    Tiles.DAMAGED: {
        (-1, 0): {
            Tiles.VERTICAL,
            Tiles.HORIZONTAL,
            Tiles.CORNER_DOWN_LEFT,
            Tiles.CORNER_DOWN_RIGHT,
            Tiles.CORNER_UP_RIGHT,
            Tiles.CORNER_UP_LEFT,
        },
        (1, 0): {
            Tiles.VERTICAL,
            Tiles.HORIZONTAL,
            Tiles.CORNER_DOWN_LEFT,
            Tiles.CORNER_DOWN_RIGHT,
            Tiles.CORNER_UP_RIGHT,
            Tiles.CORNER_UP_LEFT,
        },
        (0, 1): {
            Tiles.VERTICAL,
            Tiles.HORIZONTAL,
            Tiles.CORNER_DOWN_LEFT,
            Tiles.CORNER_DOWN_RIGHT,
            Tiles.CORNER_UP_RIGHT,
            Tiles.CORNER_UP_LEFT,
        },
        (0, -1): {
            Tiles.VERTICAL,
            Tiles.HORIZONTAL,
            Tiles.CORNER_DOWN_LEFT,
            Tiles.CORNER_DOWN_RIGHT,
            Tiles.CORNER_UP_RIGHT,
            Tiles.CORNER_UP_LEFT,
        },
    },
    Tiles.VERTICAL: {
        (-1, 0): {Tiles.CORNER_DOWN_LEFT, Tiles.CORNER_DOWN_RIGHT, Tiles.VERTICAL},
        (1, 0): {Tiles.CORNER_UP_LEFT, Tiles.CORNER_UP_RIGHT, Tiles.VERTICAL},
        (0, 1): {Tiles.CORNER_DOWN_RIGHT, Tiles.CORNER_UP_RIGHT, Tiles.VERTICAL},
        (0, -1): {Tiles.CORNER_DOWN_LEFT, Tiles.CORNER_UP_LEFT, Tiles.VERTICAL},
    },
    Tiles.HORIZONTAL: {
        (-1, 0): {Tiles.CORNER_UP_RIGHT, Tiles.CORNER_UP_LEFT, Tiles.HORIZONTAL},
        (1, 0): {Tiles.CORNER_DOWN_RIGHT, Tiles.CORNER_DOWN_LEFT, Tiles.HORIZONTAL},
        (0, 1): {Tiles.CORNER_DOWN_LEFT, Tiles.CORNER_UP_LEFT, Tiles.HORIZONTAL},
        (0, -1): {Tiles.CORNER_DOWN_RIGHT, Tiles.CORNER_UP_RIGHT, Tiles.HORIZONTAL},
    },
    Tiles.CORNER_DOWN_RIGHT: {
        (-1, 0): {Tiles.CORNER_UP_RIGHT, Tiles.CORNER_UP_LEFT, Tiles.HORIZONTAL},
        (1, 0): {Tiles.CORNER_UP_RIGHT, Tiles.CORNER_UP_LEFT, Tiles.VERTICAL},
        (0, 1): {Tiles.CORNER_DOWN_LEFT, Tiles.CORNER_UP_LEFT, Tiles.HORIZONTAL},
        (0, -1): {Tiles.CORNER_DOWN_LEFT, Tiles.CORNER_UP_LEFT, Tiles.VERTICAL},
    },
    Tiles.CORNER_DOWN_LEFT: {
        (-1, 0): {Tiles.CORNER_UP_RIGHT, Tiles.CORNER_UP_LEFT, Tiles.HORIZONTAL},
        (1, 0): {Tiles.CORNER_UP_RIGHT, Tiles.CORNER_UP_LEFT, Tiles.VERTICAL},
        (0, 1): {Tiles.CORNER_DOWN_RIGHT, Tiles.CORNER_UP_RIGHT, Tiles.VERTICAL},
        (0, -1): {Tiles.CORNER_DOWN_RIGHT, Tiles.CORNER_UP_RIGHT, Tiles.HORIZONTAL},
    },
    Tiles.CORNER_UP_RIGHT: {
        (-1, 0): {Tiles.CORNER_DOWN_LEFT, Tiles.CORNER_DOWN_RIGHT, Tiles.VERTICAL},
        (1, 0): {Tiles.CORNER_DOWN_RIGHT, Tiles.CORNER_DOWN_LEFT, Tiles.HORIZONTAL},
        (0, 1): {Tiles.CORNER_DOWN_LEFT, Tiles.CORNER_UP_LEFT, Tiles.HORIZONTAL},
        (0, -1): {Tiles.CORNER_DOWN_LEFT, Tiles.CORNER_UP_LEFT, Tiles.VERTICAL},
    },
    Tiles.CORNER_UP_LEFT: {
        (-1, 0): {Tiles.CORNER_DOWN_LEFT, Tiles.CORNER_DOWN_RIGHT, Tiles.VERTICAL},
        (1, 0): {Tiles.CORNER_DOWN_RIGHT, Tiles.CORNER_DOWN_LEFT, Tiles.HORIZONTAL},
        (0, 1): {Tiles.CORNER_DOWN_RIGHT, Tiles.CORNER_UP_RIGHT, Tiles.VERTICAL},
        (0, -1): {Tiles.CORNER_DOWN_RIGHT, Tiles.CORNER_UP_RIGHT, Tiles.HORIZONTAL},
    },
}


def is_unpassable(grid, y, x):

    width = len(grid[0])
    height = len(grid)
    if x < 0 or x == width or y < 0 or y == height:
        return True
    return False


def remove_if_present(options: List[Tiles], to_remove: Tiles) -> List[Tiles]:

    if to_remove in options:
        options.remove(to_remove)
    return options


def possible_options_to_place(grid, y, x, construction=True):
    if grid[y][x] != Tiles.DAMAGED and construction:
        return []
    allowed = {
        Tiles.VERTICAL,
        Tiles.HORIZONTAL,
        Tiles.CORNER_DOWN_LEFT,
        Tiles.CORNER_DOWN_RIGHT,
        Tiles.CORNER_UP_LEFT,
        Tiles.CORNER_UP_RIGHT,
    }
    # If we have an obstruction to the right, that eliminates a few options
    for dy, dx in ((-1, 0), (1, 0), (0, 1), (0, -1)):
        # We look around, and see what this tile is allowed to be

        tile = (
            Tiles.OBSTRUCTION
            if is_unpassable(grid, y + dy, x + dx)
            else grid[y + dy][x + dx]
        )
        res = allowed_to_place[tile][-dy, -dx]
        allowed = allowed.intersection(res)
    return list(allowed)


def calculate_cost(grid):
    cost = {
        Tiles.VERTICAL: 2,
        Tiles.HORIZONTAL: 3,
        Tiles.CORNER_DOWN_RIGHT: 5,
        Tiles.CORNER_DOWN_LEFT: 7,
        Tiles.CORNER_UP_RIGHT: 11,
        Tiles.CORNER_UP_LEFT: 13,
    }

    width = len(grid[0])
    height = len(grid)
    total_cost = 0
    for y in range(height):
        for x in range(width):
            tile = grid[y][x]
            if tile not in cost:
                continue
            total_cost += cost[tile] * (1 + y + x * 1000)
    return total_cost


def closed_loop_size(grid: List[str], y: int, x: int) -> int:
    if grid[y][x] in (Tiles.OBSTRUCTION, Tiles.DAMAGED):
        return 0

    pending = [(y, x)]
    seen = {(y, x)}
    while pending:
        y, x = pending.pop()
        for (dy, dx), connected in connections[grid[y][x]].items():
            if not connected:
                continue
            ny, nx = y + dy, x + dx
            if is_unpassable(grid, ny, nx) or not connections[grid[ny][nx]][-dy, -dx]:
                return 0
            if (ny, nx) not in seen:
                seen.add((ny, nx))
                pending.append((ny, nx))
    return len(seen)


def trace_tile_count(grid: List[str]) -> int:
    return sum(len(row) - row.count(Tiles.OBSTRUCTION) for row in grid)


def is_complete_loop(grid: List[str]) -> bool:
    if any(Tiles.DAMAGED in row for row in grid):
        return False

    for y, row in enumerate(grid):
        for x, tile in enumerate(row):
            if tile != Tiles.OBSTRUCTION:
                return closed_loop_size(grid, y, x) == trace_tile_count(grid)
    return False


def closes_short_loop(grid: List[str], y: int, x: int) -> bool:
    size = closed_loop_size(grid, y, x)
    return size > 0 and size < trace_tile_count(grid)


def get_first_damaged(grid: List[str]):
    width = len(grid[0])
    height = len(grid)
    for y in range(height):
        for x in range(width):
            if grid[y][x] == Tiles.DAMAGED:
                return y, x


def solve(grid: List[str]):

    grid, dead = pre_wire_grid(grid.copy())
    if dead:
        return None

    Q = deque([])
    Q.append(grid)
    state = grid
    A = []
    # for row in grid:
    #     print(row)

    while Q:
        state = Q.pop()
        # tmp
        if all(Tiles.DAMAGED not in row for row in state):
            A.append(state)

        if is_complete_loop(state):
            return calculate_cost(state)
        res = get_first_damaged(state)
        if res is None:
            continue
        y, x = res
        options = possible_options_to_place(state, y, x)
        for option in options:
            snapshot_state = state.copy()
            snapshot_state[y] = (
                snapshot_state[y][:x] + option + snapshot_state[y][x + 1 :]
            )
            if closes_short_loop(snapshot_state, y, x):
                continue
            snapshot_state, dead = pre_wire_grid(snapshot_state)
            if dead:
                continue
            Q.append(snapshot_state)


def rewire_grid(grid: List[str]) -> Tuple[List[str], bool, bool]:
    width = len(grid[0])
    height = len(grid)
    changed = False
    for y in range(height):
        for x in range(width):
            if grid[y][x] != Tiles.DAMAGED:
                continue
            options = possible_options_to_place(grid, y, x)
            if len(options) == 1:
                grid[y] = grid[y][:x] + options[0] + grid[y][x + 1 :]
                changed = True
                if closes_short_loop(grid, y, x):
                    return grid, changed, True
            # Dead state
            elif len(options) == 0:
                return grid, changed, True
    return grid, changed, False


def pre_wire_grid(grid: List[str]):
    changed = True
    dead = False
    while changed and not dead:
        grid, changed, dead = rewire_grid(grid)
    return grid, dead


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--real", action="store_true", help="Use your puzzle input")
    args = parser.parse_args()

    filename = "input.in" if args.real else "input.sample"
    lines = Path(__file__).with_name(filename).read_text(encoding="utf-8").splitlines()
    print(solve(lines))
