# R52-T023 check evidence

Run `python3 work/R52-T023/check.py` from the repository root. The checker extracts and runs the article's `encodeURIComponent()` and `URLSearchParams` examples under Node. It asserts the worked component and full URL encodings, compares query-string construction on the same input and checks the empty-component boundary. `results.json` records all fixtures and outputs plus runtime versions.
