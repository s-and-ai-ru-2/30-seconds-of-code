# R52-T050 Evidence

## Task Details
- **Student**: Bhavay (2601010094)
- **Task ID**: R52-T050
- **Snippet**: `content/snippets/js/s/check-array-values-are-truthy.md`
- **Issue**: https://github.com/s-and-ai-ru-2/30-seconds-of-code/issues/4

## Automated Check
To run the automated check and rebuild the project:
```bash
python3 work/R52-T050/check.py && npm run build
```

## Summary of Changes
- Added mutation testing explanation in `content/snippets/js/s/check-array-values-are-truthy.md` demonstrating regression protection.
- Added expected output text fence for the worked example.
- Included boundary case: empty array (`all([])`) evaluates to `true` (vacuous truth in `Array.prototype.every`).
- Added distinguishing test `all([1, 0, 3])` that kills the one-operation mutant replacing `arr.every` with `arr.some`.
- Created `work/R52-T050/check.py` to extract and execute the published example, verify mutant killing, test deliberate wrong-result rejection, and record tool versions and mutation results in `work/R52-T050/results.json`.
