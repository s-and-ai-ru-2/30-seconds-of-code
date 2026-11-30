# R52-T033 Check Evidence

- Article: `content/snippets/js/s/caesar-cipher.md`
- Check command: `python3 work/R52-T033/check.py && npm run build`
- Behavior verified:
  - Extracts both the primary `caesarCipher` block and the `caesarCipherLookup` comparison block directly from the article and runs them in Node.js.
  - Verifies worked examples (`'Hello World!'` with shifts `23` and `-3`, encrypt and decrypt) and boundary cases (`shift = 0`, `''`, `'123!'`).
  - Confirms `caesarCipherLookup` matches `caesarCipher` across all worked and boundary inputs.
  - Confirms a deliberate wrong published result causes `check.py` to fail with exit code `1`.
  - Site build (`npm run build`) succeeded with 909 pages built; `dist/js/s/caesar-cipher/index.html` contains the comparison section and updated examples.
- Results file: `work/R52-T033/results.json`
