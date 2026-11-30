# R52-T034 Check Evidence

- Article: `content/snippets/js/s/nth-number-root.md`
- Check command: `python3 work/R52-T034/check.py && npm run build`
- Behavior verified:
  - Extracts the JavaScript example directly from the article and runs it in Node.js.
  - Verifies the worked example (`nthRoot(32, 5) === 2`) and boundary cases (`nthRoot(0, 5) === 0`, `nthRoot(9, 1) === 9`, `nthRoot(1, 7) === 1`).
  - Tests the non-negative inverse-power invariant (`r >= 0` and `|r^n - x| <= 1e-12 * max(1, |x|)`) across the fixture `(32, 5)` and eight bounded domain variations.
  - Confirms a deliberate wrong published result causes `check.py` to fail with exit code `1`.
  - Site build (`npm run build`) succeeded with 909 pages built; `dist/js/s/nth-number-root/index.html` contains the updated code fence and invariant explanation.
- Results file: `work/R52-T034/results.json`
