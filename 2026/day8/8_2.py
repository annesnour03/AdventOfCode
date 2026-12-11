import argparse
from pathlib import Path
import math


def length_at_step(seed, step):
    return len(seed) + (step * (step + 1)) // 2


def solve(seed, start, length):
    start = int(start) + 100000000000000
    password = ""
    for l in range(int(length)):
        password += get_unencrypted_c(seed, start + l - 1)
    return password


def get_unencrypted_c(seed, idx):
    while True:
        res = predicted_originating_idx(seed, idx)
        if res < len(seed):
            return seed[res]
        idx = res


def predicted_originating_idx(seed, i):
    step = predicted_originating_step(seed, i)
    total_length_step = length_at_step(seed, step)
    start_of_step_idx = total_length_step - step
    offset_in_appended = i - start_of_step_idx

    position_copied = step - 1 + (step - offset_in_appended - 1)
    return position_copied


def predicted_originating_step(seed, i):
    # We deduce the step that i was created in
    c = i - len(seed) + 1
    if c < 0:
        return 0
    res_pos = math.ceil((-1 + (math.sqrt(8 * c + 1))) / (2))
    return res_pos


"""
step 5 (start at step - 1 idx)
0123456789 10 11 12 13 14 15 16 17 18 19
abcdeacbed  c  c  a  e  d !e  b  c  a  e
"""
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--real", action="store_true", help="Use your puzzle input")
    args = parser.parse_args()

    filename = "input.in" if args.real else "input.sample"
    lines = Path(__file__).with_name(filename).read_text(encoding="utf-8").splitlines()
    lines = [line.split(": ")[1] for line in lines]
    print(solve(*lines))
