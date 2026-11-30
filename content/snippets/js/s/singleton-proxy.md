---
title: How can I implement a singleton in JavaScript?
shortTitle: Singleton implementation
language: javascript
tags: [proxy,pattern]
cover: obelisk
excerpt: Learn how to implement the singleton design pattern in JavaScript, using the Proxy object.
listed: true
dateModified: 2021-09-28
---

A singleton is an **object-oriented software design pattern** which ensures a given class is only ever instantiated once. It can be useful in many different situations, such as creating global objects shared across an application. While JavaScript supports object-oriented programming, it doesn't provide many simple options to implement this pattern.

@[Quick refresher](/js/s/proxy-introduction)

The most flexible, albeit somewhat advanced, approach involves using the [Proxy object](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Proxy). The Proxy object is used to define so-called traps. Traps are methods that allow the definition of custom behavior for certain operations such as property lookup, assignment etc. The singleton pattern dictates that the given class can only have one instance. This means that the most useful trap is `handler.construct()`, the trap for the `new` operator.

Turns out the `handler` is itself just an object. Apart from `handler.constructor()`, we can use the handler to store the unique instance of the class we want and if it has been instantiated. In doing so, we can create a handler object that can be reused for any class we want to convert into a singleton, while also allowing us to provide additional traps for any other operations we might want to customize.

Here's the most basic version of a function that takes a `class` and converts it into a singleton, based on the above explanation:

```js
const singletonify = (className) => {
  const handler = {
    instance: null,
    construct(target, argumentsList) {
      if (!handler.instance)
        handler.instance = new target(...argumentsList);
      return handler.instance;
    }
  };

  return new Proxy(className, handler);
}
```

The invariant is that each proxy returns the same object for every `new` call. The first call constructs the object and fixes its state. Later calls return that object without running the constructor again, so their arguments have no effect.

And here is a simple practical example to better understand what it does:

```js
class MyClass {
  constructor(msg) {
    this.msg = msg;
  }

  printMsg() {
    console.log(this.msg);
  }
}

const MySingletonClass = singletonify(MyClass);

const myObj = new MySingletonClass('first');
myObj.printMsg();           // 'first'
const myObj2 = new MySingletonClass('second');
myObj2.printMsg();           // 'first'
```

The output is:

```text
first
first
```

The second construction returns the first object, so the second message remains `first`.

An empty constructor call follows the same rule. The first call creates the instance with `undefined` as its message. A later call with a message still returns that instance:

```js
class EmptyMessage {
  constructor(msg) {
    this.msg = msg;
  }
}

const EmptyMessageSingleton = singletonify(EmptyMessage);
const emptyMessage = new EmptyMessageSingleton();
const ignoredMessage = new EmptyMessageSingleton('later');

console.log(emptyMessage === ignoredMessage); // true
console.log(ignoredMessage.msg);              // undefined
```

The output is:

```text
true
undefined
```

The invariant also applies to different classes independently. These bounded checks cover repeated calls, changing arguments, an empty argument list, a `null` value and separate singleton proxies:

```js
import assert from 'node:assert/strict';

class Box {
  constructor(value) {
    this.value = value;
  }
}

const BoxSingleton = singletonify(Box);
const firstBox = new BoxSingleton(1);
assert.equal(new BoxSingleton(2), firstBox);
assert.equal(new BoxSingleton(), firstBox);
assert.equal(new BoxSingleton(null), firstBox);
assert.equal(firstBox.value, 1);

const OtherBoxSingleton = singletonify(Box);
const otherBox = new OtherBoxSingleton(2);
assert.notEqual(otherBox, firstBox);
assert.equal(new OtherBoxSingleton(3), otherBox);

class OtherClass {}
const OtherClassSingleton = singletonify(OtherClass);
assert.equal(new OtherClassSingleton(), new OtherClassSingleton());
```

Each assertion checks the invariant directly: the first object and its state persist for one proxy, while separate proxies keep separate instances.
