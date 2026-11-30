import pandas as pd
import json

from the_elf_calculator.config.paths import KAGGLE_DATA_PATH, SUBMISSION_DATA_PATH
from the_elf_calculator.algorithm.solver import solve
from the_elf_calculator.scoring.evaluator import evaluate


def main():
    # Loading data
    puzzles = pd.read_csv(
        KAGGLE_DATA_PATH / "puzzles.csv"
    )  # requires the kaggle competition data download cli to run first

    # Algorithm on the data to create the submission dataframe
    submission = solve(
        puzzles["id"],
        puzzles["starting_values"],
        puzzles["targets"],
        puzzles["value_limit"],
    )

    # Scoring on program column
    submission_score = evaluate(submission["program"])
    print(submission_score)

    # Change strings to double strings in program
    submission["program"] = submission["program"].apply(
        lambda x: json.dumps(x, separators=(",", ":"))
    )

    # put code here to validate the submission df

    # Save submission file
    SUBMISSION_DATA_PATH.mkdir(parents=True, exist_ok=True)
    submission.to_csv(SUBMISSION_DATA_PATH / "submission.csv", index=False)


if "__name__" == "__main__":
    main()
