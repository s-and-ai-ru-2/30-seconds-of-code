# R52-T028 Check Results

## Tool versions
- Node.js: v26.13.0
- Python: 3.14.7
- npm: 11.20.0

## Check 1: MyProxy worked example + boundary

**Input (extracted from article — block containing `myProxy.b = 2`):**
```js
const myProxy = new MyProxy({ a: 1 });
myProxy.b = 2;           // triggers set trap
console.log(myProxy.a);  // reads existing key — no trap fired
```

**Expected output:**
```
Called with b = 2
1
```

**Actual output:**
```
Called with b = 2
1
```

**Result:** PASS

## Check 2: failure case — class extends Proxy

**Input (extracted from article — block containing `extends Proxy`):**
```js
try {
  class Bad extends Proxy {}
} catch (e) {
  console.log(e instanceof TypeError);
  console.log(e.message);
}
```

**Expected output:**
```
true
Class extends value does not have valid prototype property undefined
```

**Actual output:**
```
true
Class extends value does not have valid prototype property undefined
```

**Result:** PASS

## Build: npm run build
- Pages built: 909
- Exit code: 0
- Result: PASS

## Failure-case explanation
`class Bad extends Proxy {}` throws a `TypeError` at class definition time because `Proxy` has no `.prototype` property — it is an exotic object, not an ordinary constructor. The workaround (returning `new Proxy(this, handler)` from the constructor) avoids subclassing entirely.
