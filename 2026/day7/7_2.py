import argparse
from pathlib import Path
from typing import NamedTuple

from sympy import Symbol, linsolve


class Coordinate(NamedTuple):
    x: int | float
    y: int | float


def find_point(known, offset, between, target):
    names = sorted(
        known.keys()
        | {name for pair in offset for name in pair}
        | {name for rule in between for name in rule}
    )
    if target not in names:
        return None

    v = {name: Symbol(name) for name in names}
    index = names.index(target)
    coords = []

    for axis in (0, 1):
        # Anchor: position = given coordinate.
        equations = [v[name] - p[axis] for name, p in known.items()]
        # Offset: target - source = delta.
        equations += [v[a] - v[b] - d[axis] for (a, b), d in offset.items()]
        # Midpoint: 2 * middle = left + right.
        equations += [2 * v[m] - v[a] - v[b] for m, a, b in between]

        result = next(iter(linsolve(equations, list(v.values()))), None)
        if result is None or result[index].free_symbols:
            return None
        coords.append(result[index])

    return tuple(coords)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--real", action="store_true", help="Use your puzzle input")
    args = parser.parse_args()

    filename = "input.in" if args.real else "input.sample"
    lines = Path(__file__).with_name(filename).read_text(encoding="utf-8").splitlines()
    known = {}
    for line in lines:
        name, sep, coords = line.partition("is at")
        if sep:
            known[name.strip()] = Coordinate(*map(int, coords.split(",")))
    offset = {}
    for line in lines:
        from_and_coord, sep, to = line.partition("from")
        if sep:
            start, _, coord = from_and_coord.partition("is")
            offset[(start.strip(), to.strip())] = Coordinate(
                *map(int, coord.split(","))
            )
    between = []
    for line in lines:
        key, sep, to = line.partition(" is between ")
        if sep:
            a, _, b = to.partition(" and ")
            between.append((key, a, b))
    print(find_point(known, offset, between, "X"))
