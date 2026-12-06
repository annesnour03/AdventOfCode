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


"""
01234567
rgbrgbrgbr

5(v) = 0+5 1+4 2+3X OF 5
3(g) = 0+3 1+2 OF 3
2(b) = 0+2 1+1 OF 2
01234567
??bg?v??
xvbg



7 = 0+7 1+6 2+5 3+4X  OF 7
3 = 1+3 2+2 OF 3
0 = 0+0 OF 0
01234567
o??v???y
o0yv0

2(v) = 0+2 1+1X OF plek 2
1(r) = 0+1 OF plek 1
012
?rv
vrx

5(b) = 0+5X 1+4 2+3X OF 5
3(g) = 1+2 2+2 OF 3
2(v) = 0+2 1+1 OF 2
0(v) = 0+0 OF 0
01234567
v?vg?b??
vbvg

7 = 0+7 1+6 OF 7
6 = 0+6 1+5 3+3 OF 6
4(o) = 0+4 1+3 OF 4
2(b) = 0+2 1+1 OF 2
01234567
??b?o?yy
yybxox

2(b) = 0+2 1+1 OF 2
01234567
??b?????
xb

2(y) = 0+2 1+1 OF 2
0(b) = 0 OF 0
012
b?y
b
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--real", action="store_true", help="Use your puzzle input")
    args = parser.parse_args()

    filename = "input.in" if args.real else "input.sample"
    lines = Path(__file__).with_name(filename).read_text(encoding="utf-8").splitlines()
    print(solve(lines))
