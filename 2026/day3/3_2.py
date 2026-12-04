import argparse
from pathlib import Path
from typing import List

TREE = "#"
GROUND = "."


def is_in_bounds_of_grid(grid, x, y):
    return not (x < 0 or x >= len(grid) or y < 0 or y >= len(grid))


def rotate_and_check(grid, candidate, diff_vec):
    rotated_diff_vec = (-diff_vec[1], diff_vec[0])
    landed = (
        candidate[0] + rotated_diff_vec[0],
        candidate[1] + rotated_diff_vec[1],
    )
    return (
        landed,
        rotated_diff_vec,
        is_in_bounds_of_grid(grid, landed[1], landed[0])
        and grid[landed[0]][landed[1]] == TREE,
    )


def find_squares(grid: List[List[str]], x: int, y: int) -> List[int]:
    # So if we start with a tree, we try to look to the right and down to find another leg.
    # After this we should rotate the vector from tree #1 -> #2 by 90 degrees and start from #2 to find #3
    # if that succeeeds, we do it again and try to to find #4. We then have a complete square

    bound_y = y + 1
    bound_x = x + 1
    if bound_y >= len(grid) or bound_x >= len(grid):
        return []
    candidates = []
    res = []
    for candidate_y in range(bound_y, len(grid)):
        for candidate_x in range(x, len(grid)):
            if grid[candidate_y][candidate_x] == TREE:
                candidates.append((candidate_y, candidate_x))

    for candidate in candidates:
        diff_vec = (candidate[0] - y, candidate[1] - x)
        new_point, diff_vec, passes = rotate_and_check(grid, candidate, diff_vec)
        if passes:
            _, _, passes = rotate_and_check(grid, new_point, diff_vec)
            if passes:
                res.append((new_point))
    return res


def solve(grid):
    squares = 0
    for y in range(len(grid)):
        for x in range(len(grid)):
            if grid[y][x] == TREE:
                result = find_squares(grid, x, y)
                squares += len(result)
    return squares


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--real", action="store_true", help="Use your puzzle input")
    args = parser.parse_args()

    filename = "input.in" if args.real else "input.sample"
    lines = Path(__file__).with_name(filename).read_text(encoding="utf-8").splitlines()
    print(solve(lines))
