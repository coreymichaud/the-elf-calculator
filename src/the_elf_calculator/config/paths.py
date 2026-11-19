from pathlib import Path

ROOT_PATH = Path(__file__).resolve().parents[3]

DATA_PATH = ROOT_PATH / "data"
KAGGLE_DATA_PATH = DATA_PATH / "kaggle"
SUBMISSION_DATA_PATH = DATA_PATH / "submission"
