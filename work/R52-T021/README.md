# R52-T021 check evidence

Run `python3 work/R52-T021/check.py` from the repository root. The checker extracts the JavaScript fence from the article and executes it under Node with a deterministic browser selection fixture. It asserts the selected text and the empty-selection boundary case. `results.json` records inputs, expected values, actual values, and runtime versions.
