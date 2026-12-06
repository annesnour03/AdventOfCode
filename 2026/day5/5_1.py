import argparse
from collections import defaultdict
from dataclasses import dataclass
import enum
import itertools
from pathlib import Path
from pprint import pprint
from typing import List


class InstructionTypes(enum.Enum):
    APPEND = 1
    MULTIPLY = 2
    DIVIDE = 3
    REPLACE_PART = 4
    OCT = 5
    BACKSPACE = 6


@dataclass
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


def calculate_effect(state, ins: Instruction):
    match ins.instruction_type:
        case InstructionTypes.APPEND:
            state = int(str(state) + str(ins.value))
        case InstructionTypes.MULTIPLY:
            state *= ins.value
        case InstructionTypes.DIVIDE:
            state //= ins.value

        case InstructionTypes.REPLACE_PART:
            state = int(
                str(state).replace(str(ins.value), str(ins.second_value))
            )

        case InstructionTypes.OCT:
            state = int(str(oct(state))[2:])

        case InstructionTypes.BACKSPACE:
            if state < 10:
                return 0
            state //= 10
    return state


def solve(instructions: List[Instruction]):
    all_possible = [
        sequence
        for k in range(1, 4)
        for sequence in itertools.product(instructions, repeat=k)
    ]
    total_map = defaultdict(list)
    for ins_set in all_possible:
        state = 0
        for ins in ins_set:
            state = calculate_effect(state,ins)

        total_map[state].append(ins_set)

    pprint(total_map)
    return sum(total_map.keys())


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
