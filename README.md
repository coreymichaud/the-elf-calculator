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

$$
\text{Score} = \sum\limits^{1000}_{p=1} |\text{program}_p|
$$

The lower the score, the better the algorithm.

## Algorithm

The solver first builds a small dictionary of useful numbers from the starting values using cheap arithmetic operations. It then processes each target, checking whether it can be constructed directly from existing numbers. If not, it tries building the target from a nearby multiple and a small remainder.

As a fallback, the solver uses a base representation and Horner's method to construct the target one digit at a time:

$$
n = (((d_k b + d_{k-1})b + \cdots)b + d_0)
$$

It chooses the base with the lowest estimated instruction cost and reuses existing values and registers whenever possible. This allows intermediate calculations to be shared across targets while keeping the number of instructions and register usage low.

```mermaid
flowchart TD
    A[Build arithmetic dictionary] --> B[Process next target]
    B --> C{Already constructed?}
    C -->|Yes| F[Next target]
    C -->|No| D{Direct or near-multiple solution?}
    D -->|Yes| E[Generate instructions]
    D -->|No| G[Use Horner's method]
    G --> E
    E --> F
    F --> B
```

## Setup

1. Install dependencies using `uv sync`.
2. Authenticate with Kaggle:

   ```bash
   uv run kaggle auth login
   ```

3. Download the competition data:

   ```bash
   uv run kaggle competitions download -c santa-2026 -p ./data/kaggle --unzip
   ```

4. Run the algorithm:

   ```bash
   uv run the-elf-calculator
   ```

The generated and validated submission will be saved to `data/submission/submission.csv`.