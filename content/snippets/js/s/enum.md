---
title: How can I define an enum in JavaScript?
shortTitle: Enum implementation
language: javascript
tags: [object,class,symbol,generator]
cover: book-chair
excerpt: Enums are part of TypeScript, but what about defining enums in plain old JavaScript? Here are a few way you can do that.
listed: true
dateModified: 2021-06-12
---

TypeScript's enums are a very convenient feature present in many other languages. JavaScript, however, does not have a similar concept at this time. But what JavaScript lacks in syntactic sugar it makes up for in terms of flexibility.

The simplest method freezes a plain object. Its keys map to their numeric positions. The class method stores the same mapping and adds an iterator that yields the keys.

Use the same seven-day fixture with both methods. The first output shows the frozen object's key-value pairs. The second shows the class's iterable string values. The final line is the boundary case: an enum with no keys iterates to an empty array.

```js
const daysEnum = Object.freeze({
  monday: 0,
  tuesday: 1,
  wednesday: 2,
  thursday: 3,
  friday: 4,
  saturday: 5,
  sunday: 6
});

class Enum {
  constructor(...keys) {
    keys.forEach((key, i) => {
      this[key] = i;
    });
    Object.freeze(this);
  }

  *[Symbol.iterator]() {
    for (let key of Object.keys(this)) yield key;
  }
}

const daysClass = new Enum(...Object.keys(daysEnum));
const emptyEnum = new Enum();

console.log(JSON.stringify(Object.entries(daysEnum)));
console.log(JSON.stringify([...daysClass]));
console.log(JSON.stringify([...emptyEnum]));
```

```text
[["monday",0],["tuesday",1],["wednesday",2],["thursday",3],["friday",4],["saturday",5],["sunday",6]]
["monday","tuesday","wednesday","thursday","friday","saturday","sunday"]
[]
```

For this fixture, both objects store seven enumerable key-value pairs, so `Object.keys()` and `Object.entries()` inspect the same seven keys and values. The class also defines an iterator on its prototype, so spreading it yields the key strings without adding an iterator name to the enum's own keys. The plain frozen object is shorter when numeric values are enough. The class is useful when iteration over the string keys is part of the interface.
