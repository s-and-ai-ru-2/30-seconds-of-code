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

While the [`Proxy`](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Proxy) object seems like it can be extended by any other class in JavaScript, that's not the case. This is due to proxy objects having very atypical semantics and being considered **exotic objects**. Simply put, this means they do not have a prototype and are not extensible.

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

// Boundary: reading an existing key bypasses the set trap — no log output.
console.log(myProxy.a); // 1
```

A common misconception is that you can subclass `Proxy` directly with `extends`, the same way you would any other built-in. This fails because `Proxy` is an exotic object with no prototype chain to inherit from:

```js
try {
  class Bad extends Proxy {}
} catch (e) {
  console.log(e instanceof TypeError); // true
  console.log(e.message);             // 'Class extends value does not have valid prototype property undefined'
}
```

The workaround shown above — returning `new Proxy(this, handler)` from the constructor — sidesteps this limitation entirely. The `new MyProxy(...)` call returns the proxy, so callers get proxy semantics without subclassing `Proxy` itself.
