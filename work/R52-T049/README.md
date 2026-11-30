# R52-T049 Evidence

## Task Details
- **Student**: Bhavay (2601010094)
- **Task ID**: R52-T049
- **Snippet**: `content/snippets/js/s/reorder-function-arguments.md`
- **Issue**: https://github.com/s-and-ai-ru-2/30-seconds-of-code/issues/3

## Automated Check
To run the automated check and rebuild the project:
```bash
python3 work/R52-T049/check.py && npm run build
```

## Summary of Changes
- Added a section explaining the resource behavior, time/space complexity, and memory allocations of `flip` in `content/snippets/js/s/reorder-function-arguments.md`.
- Added expected output text fence for the worked example.
- Included boundary case calling the flipped function with a single argument ($k=1$), where `...rest` evaluates to `[]`.
- Created `work/R52-T049/check.py` to extract and execute the published example, assert exact outputs, test deliberate wrong-result rejection, and record tool versions and resource analysis in `work/R52-T049/results.json`.
