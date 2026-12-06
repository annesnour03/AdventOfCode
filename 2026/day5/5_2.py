import argparse
from dataclasses import dataclass
import enum
from pathlib import Path
from time import monotonic
from typing import List, TypeAlias


class InstructionTypes(enum.Enum):
    APPEND = 1
    MULTIPLY = 2
    DIVIDE = 3
    REPLACE_PART = 4
    OCT = 5
    BACKSPACE = 6


@dataclass(frozen=True)
class Instruction:
    instruction_type: InstructionTypes
    value: int | None = None
    second_value: int | None = None

    def __repr__(self) -> str:
        tokens = {
            InstructionTypes.APPEND: str(self.value),
            InstructionTypes.MULTIPLY: f"*{self.value}",
            InstructionTypes.DIVIDE: f"/{self.value}",
            InstructionTypes.REPLACE_PART: f"{self.value}->{self.second_value}",
            InstructionTypes.OCT: "oct",
            InstructionTypes.BACKSPACE: "bksp",
        }
        return f"[{tokens[self.instruction_type]}]"


TotalMap: TypeAlias = dict[tuple[Instruction, ...], tuple[int, list[Instruction]]]


def calculate_effect(state, ins: Instruction):
    match ins.instruction_type:
        case InstructionTypes.APPEND:
            state = int(str(state) + str(ins.value))
        case InstructionTypes.MULTIPLY:
            state *= ins.value
        case InstructionTypes.DIVIDE:
            state //= ins.value

        case InstructionTypes.REPLACE_PART:
            state = int(str(state).replace(str(ins.value), str(ins.second_value)))

        case InstructionTypes.OCT:
            state = int(str(oct(state))[2:])

        case InstructionTypes.BACKSPACE:
            if state < 10:
                return 0
            state //= 10
    return state


def does_not_overflow(state, ins: Instruction):
    new_state = calculate_effect(state, ins)
    return new_state, new_state < 10_000


def get_candidate(total_map: TotalMap):
    for trail in total_map.keys():
        state, possible = total_map[trail]
        for item in possible:
            # New possibility check
            if (*trail, item) not in total_map:
                return (state, trail, item)


def get_moves_from_state(
    state: int, instructions: list[Instruction]
) -> list[Instruction]:
    res = []
    for ins in instructions:
        _, check = does_not_overflow(state, ins)
        if check:
            res.append(ins)
    return res


def solve(instructions: List[Instruction]):
    # Keyed by instruction trail -> (state, possible next ins)
    total_map: TotalMap = {}
    # Setup total_map once
    for ins in instructions:
        initial = calculate_effect(0, ins)
        total_map[(ins,)] = (
            initial,
            get_moves_from_state(initial, instructions),
        )
    # Find a set where the set + every possible item in the possible list as not been explored yet
    candidate = get_candidate(total_map)
    seen_results = {9}
    next_report = monotonic() + 2
    while candidate:
        now = monotonic()
        if now >= next_report:
            print(f"Recorded {sum(seen_results):,} trails", flush=True)
            next_report = now + 2

        state, trail_key, possible_next = candidate
        new_key = (*trail_key, possible_next)
        next_state = calculate_effect(state, possible_next)
        if next_state in seen_results:
            old_possible = total_map[trail_key][1]
            total_map[trail_key] = (
                state,
                [x for x in old_possible if x is not possible_next],
            )
            candidate = get_candidate(total_map)
            continue
        total_map[new_key] = (next_state, get_moves_from_state(next_state, instructions))
        candidate = get_candidate(total_map)
        seen_results.add(next_state)

    return sum(seen_results)


def parse_instructions(raw: List[str]) -> List[Instruction]:
    raw = [x.strip("[]") for x in raw]
    print("raw", raw)
    all_ins = []
    for ins in raw:
        if ins == "bksp":
            all_ins.append(Instruction(InstructionTypes.BACKSPACE))
            continue
        if ins == "oct":
            all_ins.append(Instruction(InstructionTypes.OCT))
            continue

        if "->" in ins:
            x, y = ins.split("->")
            all_ins.append(
                Instruction(
                    InstructionTypes.REPLACE_PART,
                    value=int(x),
                    second_value=int(y),
                )
            )
            continue
        if "/" in ins:
            x, y = ins.split("/")
            all_ins.append(Instruction(InstructionTypes.DIVIDE, value=int(y)))
            continue

        if "*" in ins:
            x, y = ins.split("*")
            all_ins.append(Instruction(InstructionTypes.MULTIPLY, value=int(y)))
            continue
        all_ins.append(Instruction(InstructionTypes.APPEND, value=int(ins)))

    return all_ins


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--real", action="store_true", help="Use your puzzle input")
    args = parser.parse_args()

    filename = "input.in" if args.real else "input.sample"
    lines = (
        Path(__file__).with_name(filename).read_text(encoding="utf-8").strip().split()
    )
    # print(lines.strip().split(" "))
    instructions = parse_instructions(lines)
    print(solve(instructions))
