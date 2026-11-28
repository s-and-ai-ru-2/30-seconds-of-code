# R52-T026 Check Results

## Tool versions
- Node.js: v26.13.0
- Python: 3.14.7
- npm: 11.20.0

## Check: python3 work/R52-T026/check.py

**Input (extracted from article — block containing `JSON.stringify` and `obj.a = 99`):**
```js
const obj = { a: 1 };
console.log(JSON.stringify(obj)); // {"a":1}

obj.b = 2;
console.log(JSON.stringify(obj)); // {"a":1,"b":2}

obj.c = 3;
console.log(JSON.stringify(obj)); // {"a":1,"b":2,"c":3}

obj.a = 99;
console.log(JSON.stringify(obj)); // {"a":99,"b":2,"c":3}
```

**Expected output:** `['{"a":1}', '{"a":1,"b":2}', '{"a":1,"b":2,"c":3}', '{"a":99,"b":2,"c":3}']`
**Actual output:**   same
**Exit code:** 0 — PASS

## Build: npm run build
- Pages built: 909
- Exit code: 0 — PASS

## Intermediate values
| After statement | obj |
|---|---|
| `const obj = { a: 1 }` | `{"a":1}` |
| `obj.b = 2` | `{"a":1,"b":2}` |
| `obj.c = 3` | `{"a":1,"b":2,"c":3}` |
| `obj.a = 99` (boundary: overwrite) | `{"a":99,"b":2,"c":3}` |
