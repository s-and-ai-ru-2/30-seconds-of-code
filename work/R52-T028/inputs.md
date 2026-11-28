# R52-T028 test inputs

- Worked example: `new MyProxy({ a: 1 })`, then `myProxy.b = 2`; expected trap log `Called with b = 2` and readable values `a = 1`, `b = 2`.
- Empty-object boundary: `new MyProxy({})`, then `emptyProxy.x = 0`; expected log `Called with x = 0` and stored value `0`.
- Unsupported misconception: `class Child extends Proxy {}`; expected `TypeError` because the built-in Proxy constructor has no `prototype` property.
- Deliberate mutant: replace `object[key] = value` with `object[key] = undefined`; the checker must detect that `b` is no longer `2`.

The checker extracts the actual JavaScript fence from the Markdown source and runs it with Node. A temporary mutation is used only during checking and is never written into the article.
