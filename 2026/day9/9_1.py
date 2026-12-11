import argparse
from enum import StrEnum
from pathlib import Path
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


# Keys are (dy, dx) from this tile to its neighbor. Positive dy is down.
connections = {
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
    # Tiles.HORIZONTAL: {Tiles., Tiles.CORNER_UP_RIGHT},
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


def possible_options(grid, y, x):
    if grid[y][x] != Tiles.DAMAGED:
        return []
    # Is on any of the 4 corners
    width = len(grid[0])
    height = len(grid)
    if y == 0 and x == 0:
        return [Tiles.CORNER_DOWN_RIGHT]

    if y == 0 and x == width - 1:
        return [Tiles.CORNER_DOWN_LEFT]

    if y == height - 1 and x == 0:
        return [Tiles.CORNER_UP_RIGHT]

    if y == height - 1 and x == width - 1:
        return [Tiles.CORNER_UP_LEFT]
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

        tile = ""
        if is_unpassable(grid, y + dy, x + dx):

            tile = Tiles.OBSTRUCTION
            # print("OBSTRUCTIOn", dy, dx)
        else:
            tile = grid[y + dy][x + dx]
        res = connections[tile][-dy, -dx]
        allowed = allowed.intersection(res)
        if len(allowed) == 1:
            return list(allowed)
    return list(allowed)


def rewire_grid(grid: List[str]) -> Tuple[List[str], bool]:
    width = len(grid[0])
    height = len(grid)
    changed = False
    for y in range(height):
        for x in range(width):
            options = possible_options(grid, y, x)
            if len(options) == 1:
                grid[y] = grid[y][:x] + options[0] + grid[y][x + 1 :]
                changed = True
    return grid, changed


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


def solve(grid: List[str]):

    changed = True
    while changed:
        grid, changed = rewire_grid(grid)
    return calculate_cost(grid)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--real", action="store_true", help="Use your puzzle input")
    args = parser.parse_args()

    filename = "input.in" if args.real else "input.sample"
    lines = Path(__file__).with_name(filename).read_text(encoding="utf-8").splitlines()
    print(solve(lines))
