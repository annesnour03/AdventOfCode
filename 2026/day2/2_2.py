import argparse
from pathlib import Path
from typing import Counter

PATTERN = "roygbv"

def optimal_program(program):
    counts = Counter(program)
    print(counts)
    optimal = ""
    for c in f"{PATTERN[0]}{PATTERN[:0:-1]}":
        print(c, counts[c])
        optimal += c * counts[c]

    return optimal


def walk_distance(program):
    print(program)
    distance = 0
    current_pos_in_pattern = 0
    for c in program:
        str_dist = PATTERN.find(c) - current_pos_in_pattern
        distance += (
            (len(PATTERN) + str_dist) % (len(PATTERN) + 1)
            if current_pos_in_pattern >= PATTERN.find(c)
            else str_dist
        )
        current_pos_in_pattern = PATTERN.find(c)
    return distance


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--real", action="store_true", help="Use your puzzle input")
    args = parser.parse_args()

    filename = "input.in" if args.real else "input.sample"
    lines = Path(__file__).with_name(filename).read_text(encoding="utf-8").strip()

    print(walk_distance(optimal_program(lines)))
