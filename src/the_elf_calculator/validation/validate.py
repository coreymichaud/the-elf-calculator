import csv
import json
import math
from numbers import Integral
from pathlib import Path

OPS = {"+", "-", "*", "/"}
MAX_REGISTERS = 48
MAX_INSTRUCTIONS = 4096
MAX_BYTES = 131_072
MAX_VALUE = 10**18


def _integer(value, name):
    if isinstance(value, bool):
        raise ValueError(f"{name} must be an integer")
    if isinstance(value, str) and value.isdecimal():
        value = int(value)
    if not isinstance(value, Integral):
        raise ValueError(f"{name} must be an integer")
    return int(value)


def _array(value, name):
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{name} is not valid JSON") from exc
    if not isinstance(value, (list, tuple)):
        raise ValueError(f"{name} must be a list or JSON array")
    return list(value)


def _rows(table):
    if isinstance(table, (str, Path)):
        with open(table, newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)
            return list(reader.fieldnames or []), list(reader)
    if hasattr(table, "columns") and hasattr(table, "to_dict"):
        return list(table.columns), table.to_dict(orient="records")
    raise TypeError("Pass a CSV path or a pandas DataFrame")


def validate_program(puzzle, program):
    """Raise ValueError if one program breaks any calculator rule."""
    puzzle_id = str(puzzle["id"])
    starts = _array(puzzle["starting_values"], "starting_values")
    targets = _array(puzzle["targets"], "targets")
    limit = _integer(puzzle["value_limit"], "value_limit")
    registers = _integer(puzzle.get("registers", MAX_REGISTERS), "registers")

    if not 1 <= registers <= MAX_REGISTERS:
        raise ValueError(
            f"{puzzle_id}: registers must be between 1 and {MAX_REGISTERS}"
        )
    if not 1 <= limit <= MAX_VALUE:
        raise ValueError(f"{puzzle_id}: invalid value_limit")
    if not starts or len(starts) > registers:
        raise ValueError(f"{puzzle_id}: invalid number of starting values")

    starts = [_integer(v, "starting value") for v in starts]
    targets = [_integer(v, "target") for v in targets]
    if any(not 1 <= v <= limit for v in starts + targets):
        raise ValueError(
            f"{puzzle_id}: starting values and targets must be in [1, value_limit]"
        )

    if isinstance(program, str):
        cell = program
        try:
            program = json.loads(program)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{puzzle_id}: program is not valid JSON") from exc
    else:
        cell = json.dumps(program, separators=(",", ":"))

    if not isinstance(program, list):
        raise ValueError(f"{puzzle_id}: program must be a JSON array")
    if len(cell.encode("utf-8")) > MAX_BYTES:
        raise ValueError(f"{puzzle_id}: program exceeds {MAX_BYTES} UTF-8 bytes")
    if len(program) > MAX_INSTRUCTIONS:
        raise ValueError(
            f"{puzzle_id}: program exceeds {MAX_INSTRUCTIONS} instructions"
        )

    state = [None] * registers
    state[: len(starts)] = starts
    missing = set(targets) - set(starts)

    for step, instruction in enumerate(program):
        if not isinstance(instruction, (list, tuple)) or len(instruction) != 4:
            raise ValueError(f"{puzzle_id}: instruction {step} must have four fields")
        op, left_reg, right_reg, destination = instruction
        if not isinstance(op, str) or op not in OPS:
            raise ValueError(
                f"{puzzle_id}: instruction {step} has invalid operator {op!r}"
            )

        indexes = [
            _integer(left_reg, "source register"),
            _integer(right_reg, "source register"),
            _integer(destination, "destination register"),
        ]
        if any(not 0 <= index < registers for index in indexes):
            raise ValueError(
                f"{puzzle_id}: instruction {step} uses an out-of-range register"
            )
        left_reg, right_reg, destination = indexes
        left, right = state[left_reg], state[right_reg]
        if left is None or right is None:
            raise ValueError(f"{puzzle_id}: instruction {step} reads an empty register")

        if op == "+":
            result = left + right
        elif op == "-":
            result = left - right
        elif op == "*":
            result = left * right
        else:
            if left % right:
                raise ValueError(f"{puzzle_id}: instruction {step} divides inexactly")
            result = left // right

        if not 1 <= result <= limit:
            raise ValueError(
                f"{puzzle_id}: instruction {step} creates an illegal value"
            )
        state[destination] = result
        missing.discard(result)

    if missing:
        raise ValueError(
            f"{puzzle_id}: program did not create target(s): {sorted(missing)[:5]}"
        )
    return len(program)


def validate_submission(puzzles, submission):
    """Validate every row and return the total instruction count.

    Both arguments may be CSV paths or pandas DataFrames.
    """
    puzzle_columns, puzzle_rows = _rows(puzzles)
    submission_columns, submission_rows = _rows(submission)
    required = {"id", "starting_values", "targets", "value_limit"}
    if not required.issubset(puzzle_columns):
        raise ValueError(f"puzzles must contain columns: {sorted(required)}")
    if submission_columns != ["id", "program"]:
        raise ValueError(
            "submission must have exactly these columns, in order: id, program"
        )

    puzzle_map = {}
    for row in puzzle_rows:
        puzzle_id = str(row.get("id", ""))
        if not puzzle_id or puzzle_id == "nan" or puzzle_id in puzzle_map:
            raise ValueError(f"invalid or duplicate puzzle id: {puzzle_id!r}")
        puzzle_map[puzzle_id] = row

    programs = {}
    for row in submission_rows:
        raw_id = row.get("id")
        if raw_id is None or (isinstance(raw_id, float) and math.isnan(raw_id)):
            raise ValueError("submission contains an empty id")
        puzzle_id = str(raw_id)
        if puzzle_id in programs:
            raise ValueError(f"duplicate submission id: {puzzle_id}")
        programs[puzzle_id] = row.get("program")

    if programs.keys() != puzzle_map.keys():
        missing = sorted(puzzle_map.keys() - programs.keys())
        extra = sorted(programs.keys() - puzzle_map.keys())
        raise ValueError(
            f"submission ID mismatch; missing={missing[:5]}, extra={extra[:5]}"
        )

    return sum(
        validate_program(puzzle_map[key], value) for key, value in programs.items()
    )
