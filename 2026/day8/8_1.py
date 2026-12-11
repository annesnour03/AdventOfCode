import argparse
from pathlib import Path


def solve(seed, start, length):
    pos = 0
    start, length = int(start), int(length)
    while len(seed) < start + length:
        to_copy = seed[pos : (2 * pos) + 1]
        seed = seed + to_copy[::-1]
        pos += 1

    return seed[start - 1 : start + length - 1]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--real", action="store_true", help="Use your puzzle input")
    args = parser.parse_args()

    filename = "input.in" if args.real else "input.sample"
    lines = Path(__file__).with_name(filename).read_text(encoding="utf-8").splitlines()
    lines = [line.split(": ")[1] for line in lines]
    print(solve(*lines))
