# R52-T027 Check Results

## Tool versions
- Node.js: v26.13.0
- Python: 3.14.7
- npm: 11.20.0

## Check: python3 work/R52-T027/check.py

**Input (extracted from article — block containing `regexp.test`):**
```js
const regexp = /^abc$/;

console.log(regexp.test('abc'));   // true  — exact match
console.log(regexp.test('abcd'));  // false — 'd' follows 'c', so '$' fails
console.log(regexp.test(''));      // false — empty string does not contain 'abc'
```

**Expected output:** `["true", "false", "false"]`
**Actual output:**   `["true", "false", "false"]`
**Exit code:** 0 — PASS

## Build: npm run build
- Pages built: 909
- Exit code: 0 — PASS

## Step-by-step derivation
`/^abc$/` applied to `'abc'`:
1. `^` — cursor is at position 0 (start of string) ✓
2. `abc` — matches characters at positions 0–2 literally ✓
3. `$` — cursor is now at position 3 (end of string) ✓
→ result: `true`

`/^abc$/` applied to `'abcd'`:
1. `^` — start of string ✓
2. `abc` — matches positions 0–2 ✓
3. `$` — cursor is at position 3, but `'d'` still remains → `$` fails ✗
→ result: `false`
