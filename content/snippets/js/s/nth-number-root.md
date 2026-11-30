---
title: Calculate the nth root of a number in JavaScript
shortTitle: Nth root of number
language: javascript
tags: [math]
cover: tree-roots
excerpt: Use `Math.pow()` to calculate the nth root of a given number in JavaScript.
listed: true
dateModified: 2024-02-17
---

The **nth root** of a number `x` is a value that, when multiplied by itself `n` times, gives `x`. The nth root can also be expressed as a **power** of `x`, where `x ^ (1/n)` is equal to the nth root of `x`.

Given this, we can use `Math.pow()` to calculate the nth root of a given number. Simply pass it the number `x` and a power of `1 / n`, and you'll get the nth root of `x`.

```js
const nthRoot = (x, n) => Math.pow(x, 1 / n);

const fifthRoot = nthRoot(32, 5); // 2

// Boundary cases: zero radicand, degree 1 and unit radicand
const zeroRoot = nthRoot(0, 5);   // 0
const firstRoot = nthRoot(9, 1);  // 9
const unitRoot = nthRoot(1, 7);   // 1
```

For any finite `x >= 0` and `n > 0`, `r = nthRoot(x, n)` satisfies `r >= 0` and the inverse-power invariant `Math.abs(Math.pow(r, n) - x) <= 1e-12 * Math.max(1, x)`. On `(32, 5)`, the exponent `1 / 5` is `0.2`, `Math.pow(32, 0.2)` returns `2` and `Math.pow(2, 5)` recovers `32`. Because `1 / n` is a binary float, `nthRoot(1000, 3)` evaluates `Math.pow(1000, 0.3333333333333333)` to `9.999999999999998`, whose cube stays within the tolerance bound. The precondition `x >= 0` matters because negative radicands with fractional exponents like `1 / 3` return `NaN` in `Math.pow()`.
