---
title: Minimize DOM access in JavaScript
shortTitle: Minimize DOM access
language: javascript
tags: [browser]
cover: armchair
excerpt: Increase your JavaScript code's performance when working with the DOM by leveraging this simple trick.
listed: true
dateModified: 2021-06-12
---

DOM operations, including accessing the DOM, are generally slow. This is usually not a problem until you have to perform many DOM operations and your JavaScript application's performance starts to suffer. A very quick trick to increase performance is to store DOM elements or their values in local variables if you plan to access them multiple times.

For an existing element with the ID `my-element`, the repeated lookups below can be replaced by one lookup whose result is reused:

```js
// This is slow, it accesses the DOM element multiple times
document.querySelector('#my-element').classList.add('my-class');
document.querySelector('#my-element').textContent = 'hello';
document.querySelector('#my-element').hidden = false;

// This is faster, it stores the DOM element in a variable
const myElement = document.querySelector('#my-element');
myElement.classList.add('my-class');
myElement.textContent = 'hello';
myElement.hidden = false;

console.log(myElement.className + '|' + myElement.textContent + '|' + myElement.hidden);
```

With the input `<div id="my-element"></div>`, the example prints:

```text
my-class|hello|false
```

The invariant is: both versions leave the selected element with the `my-class` class, the text `hello`, and `hidden === false`. The slow version performs three selector lookups for its three updates; the cached version performs one lookup and reuses that same element for all three. This also holds at the boundary where the element already has the class and text, and is already visible: adding the class again and assigning the same values leaves that state unchanged. The element must exist, because this example intentionally does not handle a missing selector.

Note that, while this trick may come in handy, it comes with the caveat that if you later remove the DOM element and you still have it stored in a variable, the variable should be set to `null` to avoid potential memory leaks.
