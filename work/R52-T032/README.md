# R52-T032 Check Evidence

- Article: `content/snippets/js/s/prevent-string-being-escaped.md`
- Check command: `python3 work/R52-T032/check.py && npm run build`
- Behavior verified:
  - Extracts the JavaScript example directly from the article and runs it in Node.js.
  - Verifies the worked template literal `` `C:\web\index.html` `` evaluates to `'C:webindex.html'` (length `15`, correcting the original `'C:web.html'` comment), while `` String.raw`C:\web\index.html` `` preserves both backslashes (`'C:\\web\\index.html'`, length `17`).
  - Verifies boundary cases: empty raw template `` String.raw`` `` (`''`) and single escape sequence `` `\n` `` (`'\n'`, length `1`) vs `` String.raw`\n` `` (`'\\n'`, length `2`).
  - Confirms a deliberate wrong published result causes `check.py` to fail with exit code `1`.
  - Site build (`npm run build`) succeeded with 909 pages built; `dist/js/s/prevent-string-being-escaped/index.html` contains the updated code fence and explanation.
- Results file: `work/R52-T032/results.json`
