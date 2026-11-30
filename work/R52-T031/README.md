# R52-T031 Check Evidence

- Article: `content/snippets/js/s/data-structures-tree.md`
- Check command: `python3 work/R52-T031/check.py && npm run build`
- Behavior verified:
  - Extracts the `TreeNode`/`Tree` implementation and worked example directly from the article and runs them in Node.js.
  - Confirms `preOrder` equals `['AB', 'AC', 'BC', 'BG']` (fixing the original `'BCG'` typo), `removedExisting` equals `true`, `postOrder` equals `['AC', 'AB']`, and all node property assertions match.
  - Verifies boundary cases (`tree.remove(99) === false`, `tree.find(99) === undefined`, and single-node `Tree(0, 'ROOT')` having `isLeaf === true` and `hasChildren === false`).
  - Confirms a deliberate wrong published result causes `check.py` to fail with exit code `1`.
  - Site build (`npm run build`) succeeded with 909 pages built; `dist/js/s/data-structures-tree/index.html` contains the updated code fence and explanation.
- Results file: `work/R52-T031/results.json`
