import argparse
from pathlib import Path

WILDCARD = "?"


def fits(barcode, size):
    slots = {}
    for index, color in enumerate(barcode):
        if color == WILDCARD:
            continue
        slot = index % size
        # If slot is taken
        if slot in slots and slots[slot] != color:
            return False
        slots[slot] = color
    return True


def get_minimum_print(barcode):
    for size in range(1, len(barcode)):
        if fits(barcode, size):
            return size
    return len(barcode)


def solve(lines):
    total_cost = 0
    for barcode in lines:
        print()
        cost = get_minimum_print(barcode)
        print("COST FOR BARCODE IS", cost)
        total_cost += cost

    return total_cost


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--real", action="store_true", help="Use your puzzle input")
    args = parser.parse_args()

    filename = "input.in" if args.real else "input.sample"
    lines = Path(__file__).with_name(filename).read_text(encoding="utf-8").splitlines()
    line = "".join(lines)
    print(get_minimum_print(line))
