import json
import pandas as pd


class _Solver:
    def __init__(self, starts, targets, limit, registers=48):
        self.limit = int(limit)
        self.registers = [None] * registers
        self.instructions = []
        self.targets = set(targets)
        self.made = set(starts)
        self.locations = {}
        self.pinned = set(range(len(starts)))
        self.anchors = []

        for i, value in enumerate(starts):
            self.registers[i] = value
            self.locations.setdefault(value, i)

        # Leave one register for the working value; keep small constants shared.
        needs_work = any(target not in self.made for target in targets)
        self.base = min(16, self.limit, max(1, registers - len(starts) - 1))
        if needs_work and self.base >= 2:
            for value in range(1, self.base + 1):
                if value not in self.locations:
                    destination = self._free()
                    if value == 1:
                        self._emit("/", 0, 0, destination)
                    else:
                        self._emit(
                            "+",
                            self.locations[value - 1],
                            self.locations[1],
                            destination,
                        )
                self.pinned.add(self.locations[value])

        self.anchor_limit = max(0, registers - len(self.pinned) - 1)
        self.work = self._free() if needs_work else None

    def _free(self):
        used = self.pinned | set(self.anchors)
        if hasattr(self, "work") and self.work is not None:
            used.add(self.work)
        for i, value in enumerate(self.registers):
            if i not in used and value is None:
                return i
        for i in range(len(self.registers)):
            if i not in used:
                self._clear(i)
                return i
        raise ValueError("not enough free registers to construct another value")

    def _clear(self, register):
        old = self.registers[register]
        if old is not None and self.locations.get(old) == register:
            replacement = next(
                (
                    i
                    for i, value in enumerate(self.registers)
                    if i != register and value == old
                ),
                None,
            )
            if replacement is None:
                del self.locations[old]
            else:
                self.locations[old] = replacement
        self.registers[register] = None

    def _emit(self, op, left_reg, right_reg, destination):
        left, right = self.registers[left_reg], self.registers[right_reg]
        if op == "+":
            result = left + right
        elif op == "-":
            result = left - right
        elif op == "*":
            result = left * right
        else:
            if right == 0 or left % right:
                raise ValueError("solver attempted inexact division")
            result = left // right

        if not 1 <= result <= self.limit:
            raise ValueError(f"solver attempted illegal value: {result}")
        self.made.add(result)
        if result in self.locations:
            return self.locations[result]

        self._clear(destination)
        self.registers[destination] = result
        self.locations[result] = destination
        self.instructions.append([op, left_reg, right_reg, destination])
        return destination

    def _finish(self, result_register):
        if result_register != self.work or self.anchor_limit == 0:
            return
        if len(self.anchors) == self.anchor_limit:
            next_work = self.anchors.pop(0)
            self._clear(next_work)
        else:
            self.anchors.append(self.work)
            next_work = self._free()
        if self.work not in self.anchors:
            self.anchors.append(self.work)
        self.work = next_work

    def _direct(self, target):
        values = list(self.locations.items())
        for i, (a, ar) in enumerate(values):
            for b, br in values[i:]:
                if a + b == target:
                    return self._emit("+", ar, br, self.work)
                if a - b == target:
                    return self._emit("-", ar, br, self.work)
                if b - a == target:
                    return self._emit("-", br, ar, self.work)
                if a * b == target:
                    return self._emit("*", ar, br, self.work)
                if b and a % b == 0 and a // b == target:
                    return self._emit("/", ar, br, self.work)
                if a and b % a == 0 and b // a == target:
                    return self._emit("/", br, ar, self.work)
        return None

    def _near_multiple(self, target):
        if self.base < 2:
            return None
        for anchor, anchor_reg in list(self.locations.items()):
            for factor in range(2, self.base + 1):
                product = anchor * factor
                if product > self.limit:
                    continue
                if product == target:
                    return self._emit(
                        "*", anchor_reg, self.locations[factor], self.work
                    )
                for remainder in range(1, self.base):
                    if product + remainder == target:
                        reg = self._emit(
                            "*", anchor_reg, self.locations[factor], self.work
                        )
                        return self._emit(
                            "+", reg, self.locations[remainder], self.work
                        )
                    if product - remainder == target:
                        reg = self._emit(
                            "*", anchor_reg, self.locations[factor], self.work
                        )
                        return self._emit(
                            "-", reg, self.locations[remainder], self.work
                        )
        return None

    @staticmethod
    def _digits(number, base):
        result = []
        while number:
            number, digit = divmod(number, base)
            result.append(digit)
        return result[::-1]

    def _horner(self, target):
        if self.base < 2:
            raise ValueError("no free registers for the arithmetic dictionary")
        choices = []
        for base in range(2, self.base + 1):
            digits = self._digits(target, base)
            cost = len(digits) - 1 + sum(digit != 0 for digit in digits[1:])
            choices.append((cost, -base, base, digits))
        _, _, base, digits = min(choices)
        value_reg = self.locations[digits[0]]
        for digit in digits[1:]:
            value_reg = self._emit("*", value_reg, self.locations[base], self.work)
            if digit:
                value_reg = self._emit("+", value_reg, self.locations[digit], self.work)
        return value_reg

    def solve(self):
        for target in self.targets:
            if target in self.made:
                continue
            result = self._direct(target)
            if result is None:
                result = self._near_multiple(target)
            if result is None:
                result = self._horner(target)
            self._finish(result)
        return self.instructions


def _parse(values):
    if isinstance(values, str):
        values = json.loads(values)
    if not isinstance(values, (list, tuple)):
        raise ValueError("starting_values and targets must be JSON arrays")
    if any(type(value) is not int or value <= 0 for value in values):
        raise ValueError("starting_values and targets must be positive integers")
    return list(values)


def solve(ids, starting_values, targets, value_limits):
    """Return the submission DataFrame expected by the project's main.py."""
    ids = list(ids)
    starting_values = list(starting_values)
    targets = list(targets)
    value_limits = list(value_limits)
    if not (len(ids) == len(starting_values) == len(targets) == len(value_limits)):
        raise ValueError("the puzzle input columns must all have the same length")

    rows = []
    for puzzle_id, starts, goals, limit in zip(
        ids, starting_values, targets, value_limits
    ):
        starts, goals = _parse(starts), _parse(goals)
        limit = int(limit)
        if not 1 <= limit <= 10**18 or any(value > limit for value in starts + goals):
            raise ValueError(f"{puzzle_id}: value_limit or puzzle values are invalid")
        program = _Solver(starts, goals, limit).solve()
        if (
            len(program) > 4096
            or len(json.dumps(program, separators=(",", ":")).encode()) > 131_072
        ):
            raise ValueError(f"{puzzle_id}: solver exceeded the program size limit")
        rows.append({"id": puzzle_id, "program": program})
    return pd.DataFrame(rows, columns=["id", "program"])
