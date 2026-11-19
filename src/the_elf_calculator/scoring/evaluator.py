def evaluate(program: list[list[int | str]]) -> int:
    score = 0

    for row in program:
        score += len(row)

    return score
