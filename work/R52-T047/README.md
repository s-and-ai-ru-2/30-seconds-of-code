# R52-T047 Evidence

## Task Details
- **Student**: Bhavay (2601010094)
- **Task ID**: R52-T047
- **Snippet**: `content/snippets/js/s/construct-url.md`
- **Issue**: https://github.com/s-and-ai-ru-2/30-seconds-of-code/issues/41

## Automated Check
To run the automated check and rebuild the project:
```bash
python3 work/R52-T047/check.py && npm run build
```

## Summary of Changes
- Added step-by-step intermediate string interpolation derivation to the naive template literal example in `content/snippets/js/s/construct-url.md`.
- Added expected output text fence for the worked example.
- Included boundary case showing how unencoded parameter characters (`"a&b=c"`) inject unexpected query parameters into the resulting URL.
- Created `work/R52-T047/check.py` to extract and execute the published example, assert exact outputs, test deliberate wrong-result rejection, and record tool versions and step derivations in `work/R52-T047/results.json`.
