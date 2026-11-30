"""
Rules for validation:

1. Only two columns: `id` and `program`
2. Every `id` is the text "scored_0001", ..., "scored_1000"
3. `program` is a list of lists, where a list is in the form like [""+"", 0, 1, 2] so the operator is double quoted and
    can be a "+", "-", "*", or "/"
4. There are 48 registers per puzzle
5. There is a max instructions per program of 4096
6. Any register can't be larger than 10^18
"""
