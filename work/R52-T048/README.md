# R52-T048 Evidence

## Task Details
- **Student**: Bhavay (2601010094)
- **Task ID**: R52-T048
- **Snippet**: `content/snippets/js/s/transpose-matrix.md`
- **Issue**: https://github.com/s-and-ai-ru-2/30-seconds-of-code/issues/2

## Automated Check
To run the automated check and rebuild the project:
```bash
python3 work/R52-T048/check.py && npm run build
```

## Summary of Changes
- Documented limitations and contract for matrix transposition in `content/snippets/js/s/transpose-matrix.md`.
- Added expected output text fence for the worked example.
- Included boundary case transposing a $1 \times 3$ row vector into a $3 \times 1$ column vector.
- Documented unsupported failure case: `transpose([])` throws `TypeError` because `arr[0]` is `undefined`.
- Created `work/R52-T048/check.py` to extract and execute the published example, assert exact outputs, test deliberate wrong-result rejection, and record tool versions and test cases in `work/R52-T048/results.json`.
