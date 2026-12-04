import argparse
from collections import Counter
from math import prod
from pathlib import Path


def solve(lines):
    counts = Counter(map(int, lines))
    top_three = counts.most_common(3)
    return prod(value for value, _ in top_three)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--real", action="store_true", help="Use your puzzle input")
    args = parser.parse_args()

    filename = "input.in" if args.real else "input.sample"
    lines = Path(__file__).with_name(filename).read_text(encoding="utf-8").splitlines()
    print(solve(lines))
