# The Elf Calculator

[Santa 2026 – The Elf Calculator](https://www.kaggle.com/competitions/santa-2026/overview) is a Kaggle optimization competition focused on constructing large target numbers from small starting values using arithmetic operations. The objective is to develop efficient algorithms that generate valid sequences of calculations while minimizing the total number of operations required. The challenge emphasizes mathematical reasoning, algorithm design, and optimization rather than traditional machine learning.

## Rules and Constraints

- Puzzles: Solve all 1,000 arithmetic challenges.
- Registers: Use a maximum of 48 registers.
- Operations: Only addition (+), subtraction (−), multiplication (×), and division (÷).
- Target: Construct each specified number, potentially as large as $10^{18}$, from the given starting values.
- Objective: Minimize the total number of instructions across all puzzles.

## Scoring

Algorithms are evaluated by replaying the arithmetic program for each of the 1,000 scored puzzles. The score is the total number of instructions across all 1,000 programs.

$\text{Score} = \sum\limits^{1000}_{p=1} |\text{program}_p|$

The lower the score, the better the algorithm.

## Setup

fix this later, but

1. uv run kaggle auth login and sign in
2. uv run kaggle competitions download -c santa-2026 -p ./data/kaggle --unzip