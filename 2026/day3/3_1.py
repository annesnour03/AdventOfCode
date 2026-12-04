import argparse
from pathlib import Path

TREE = "#"
GROUND = "."


def check_diagonal_tree(grid, x, y, n):
    landed_x = x + n
    landed_y = y + n
    if landed_x >= len(grid) or landed_y >= len(grid):
        return False
    if (
        grid[y][x] == TREE
        and grid[landed_y][landed_x] == TREE
        and grid[y][landed_x] == TREE
        and grid[landed_y][x] == TREE
    ):
        return True


def solve(grid):
    squares = 0
    for y in range(len(grid)):
        for x in range(len(grid)):
            print()
            for i in range(1, len(grid)):
                if check_diagonal_tree(grid, x, y, i):
                    print(y, x, "size=", i)
                    squares += 1
    return squares


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--real", action="store_true", help="Use your puzzle input")
    args = parser.parse_args()

    filename = "input.in" if args.real else "input.sample"
    lines = Path(__file__).with_name(filename).read_text(encoding="utf-8").splitlines()
    print(lines)
    print(solve(lines))
