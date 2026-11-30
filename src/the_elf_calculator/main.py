import pandas as pd
import json

from the_elf_calculator.config.paths import KAGGLE_DATA_PATH, SUBMISSION_DATA_PATH
from the_elf_calculator.algorithm.solver import solve
from the_elf_calculator.scoring.evaluator import evaluate
from the_elf_calculator.validation.validate import validate_submission


def main():
    # Load competition data
    puzzles = pd.read_csv(KAGGLE_DATA_PATH / "puzzles.csv")

    # Generate submission
    submission = solve(
        puzzles["id"],
        puzzles["starting_values"],
        puzzles["targets"],
        puzzles["value_limit"],
    )

    # Validate programs before saving
    instruction_count = validate_submission(puzzles, submission)
    print(f"Validation passed! Total instructions: {instruction_count}")

    # Calculate score
    submission_score = evaluate(submission["program"])
    print(f"Submission score: {submission_score}")

    # Convert programs to compact JSON strings for CSV
    submission["program"] = submission["program"].apply(
        lambda x: json.dumps(x, separators=(",", ":"))
    )

    # Save submission
    SUBMISSION_DATA_PATH.mkdir(parents=True, exist_ok=True)
    submission_path = SUBMISSION_DATA_PATH / "submission.csv"
    submission.to_csv(submission_path, index=False)

    # Validate the actual saved CSV
    validate_submission(puzzles, submission_path)

    print(f"Submission saved and validated: {submission_path}")


if __name__ == "__main__":
    main()
