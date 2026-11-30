# R52-T024 check evidence

Run `python3 work/R52-T024/check.py` from the repository root. The checker extracts and executes the tokenization code fence under Node. It verifies the worked article fixture and five bounded variations, including empty input, punctuation, one-character words, case folding, hyphens, and apostrophes. It asserts the invariant that each output token has at least two lowercase characters. `results.json` records the fixture, expected and actual values, and runtime versions.
