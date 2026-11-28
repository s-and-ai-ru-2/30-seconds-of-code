# R52-T028 inputs

- Worked: `new MyProxy({ a: 1 })`, then `myProxy.b = 2`; expected trap log `Called with b = 2` and readable values `a = 1`, `b = 2`.
- Empty-object boundary: `new MyProxy({})`, then `emptyProxy.x = 0`; expected log `Called with x = 0` and stored value `0`.
- Unsupported misconception: `class Child extends Proxy {}`; expected a `TypeError` because `Proxy` is not a constructible base class.
