import argparse
from pathlib import Path
from typing import NamedTuple


class Coordinate(NamedTuple):
    x: int
    y: int

    def __add__(self, other: "Coordinate") -> "Coordinate":
        return Coordinate(self.x + other.x, self.y + other.y)


# @cache
def find_location(loc, known, offset, between):
    args = known, offset, between
    if loc in known:
        return known[loc]
    for key in offset.keys():
        if loc in key:
            if key[0] == loc:
                return find_location(key[1], *args) + offset[key]
    if loc in between:
        a, b = between[loc]
        loc_a = find_location(a, *args)
        loc_b = find_location(b, *args)
        return Coordinate((loc_a.x + loc_b.x) // 2, (loc_a.y + loc_b.y) // 2)


def solve(known, offset, between):
    return find_location("SHOVEL", known, offset, between)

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
    between = {}
    for line in lines:
        key, sep, to = line.partition(" is between ")
        if sep:
            a, _, b = to.partition(" and ")
            between[key] = (a, b)
    print(solve(known, offset, between))
