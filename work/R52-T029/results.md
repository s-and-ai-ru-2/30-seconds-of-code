# R52-T029 Check Results

## Tool versions
- Node.js: v26.13.0
- Python: 3.14.7
- npm: 11.20.0

## Check: python3 work/R52-T029/check.py

**Input (extracted from article):**
```js
const square = a => a * a;

console.log(square(4)); // 16
console.log(square(0)); // 0
```

**Expected output:**
```
16
0
```

**Actual output:**
```
16
0
```

**Exit code:** 0  
**Result:** PASS

## Build: npm run build
- Pages built: 909
- Exit code: 0
- Result: PASS

## Mutation design

One-operation mutant: replace `a * a` with `a + a`.

| Input | Correct (`a * a`) | Mutant (`a + a`) |
|-------|-------------------|------------------|
| `square(4)` | `16` | `8` |
| `square(0)` | `0` | `0` |

The assertion `["16", "0"]` catches the mutant on `square(4)` (16 ≠ 8).  
The mutant is not committed — only the test is.
