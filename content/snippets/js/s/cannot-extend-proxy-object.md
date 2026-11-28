---
title: You can't extend JavaScript's Proxy object
shortTitle: Extending the Proxy object
language: javascript
tags: [proxy]
cover: icebreaker
excerpt: Turns out the Proxy object is not extensible, but there's a way around its limitations.
listed: true
dateModified: 2023-04-17
---

While the [`Proxy`](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Proxy) object seems like it can be extended by any other class in JavaScript, that's not the case. The built-in `Proxy` constructor has no `prototype` property, so it cannot be used as the base class in an `extends` clause. Proxy instances are **exotic objects**: their internal operations are forwarded to a target object, so their observable prototype and extensibility behavior depends on that target and the handler.

@[Quick refresher](/js/s/proxy-introduction)

So how do you extend a proxy object? You don't. You can, however, create a class that returns a proxy by returning it from the constructor. After all, this is probably the sort of behavior you're after.

```js
class MyProxy {
  constructor(value) {
    Object.keys(value).forEach(key => (this[key] = value[key]));
    return new Proxy(this, {
      set(object, key, value) {
        console.log(`Called with ${key} = ${value}`);
        object[key] = value;
        return true;
      }
    });
  }
}

const myProxy = new MyProxy({ a: 1 });
myProxy.b = 2; // LOGS: 'Called with b = 2'
console.log(myProxy.a); // 1
console.log(myProxy.b); // 2
```

The constructor first copies the input's own enumerable string-keyed properties onto the instance. It then returns a proxy around that instance. Assigning a new property such as `b` invokes the `set` trap, which logs the assignment, stores the value on the target object, and returns `true` to report success. Reading `a` or `b` does not invoke this `set` trap.

This is not the same as extending the built-in `Proxy` constructor. A class may return an object from its constructor, so `new MyProxy(...)` evaluates to the returned proxy. Attempting to use `class Child extends Proxy {}` is unsupported because `Proxy` is not a normal constructible base class. The example's contract is to wrap an instance and intercept property writes, not to create a subclass of `Proxy`.

An empty input is also valid: `new MyProxy({})` starts with no copied own properties, and assigning `emptyProxy.x = 0` still invokes the `set` trap and stores the zero value.
