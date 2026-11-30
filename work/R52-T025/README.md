# R52-T025 check evidence

Run `python3 work/R52-T025/check.py` from the repository root. The checker extracts and executes the article's synchronous callback example under Node. It asserts the worked `[1, 2, 3]` input maps to `[3, 5, 7]`, then checks the empty-array boundary. The callback returns values instead of writing to the console. `results.json` records inputs, expected and actual values, and runtime versions.
