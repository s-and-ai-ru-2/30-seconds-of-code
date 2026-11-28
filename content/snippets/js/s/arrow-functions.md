---
title: Introduction to arrow functions in JavaScript
shortTitle: Arrow functions introduction
language: javascript
tags: [function]
cover: arrow-functions
excerpt: JavaScript arrow functions are a very useful tool to learn and master. Here's a complete introduction to everything you need to know.
listed: true
dateModified: 2021-06-12
---

## Syntax

In order to understand arrow function syntax, we should start by refactoring a regular function step by step:

```js
function square(a) {
  return a * a;
}

square(5); // 25
```

The function is called with the literal input `5`. Its expected result is `25`: the parameter `a` receives `5`, and the body evaluates the single multiplication `5 * 5`. The function-declaration form can be assigned to a variable as a function expression:

```js
const squareExpression = function (a) {
  return a * a;
};
squareExpression(5); // 25
```

Then, the regular `function` expression can be rewritten as an arrow function:

```js
const squareBlock = (a) => {
  return a * a;
};
squareBlock(5); // 25
```

With one parameter, the parentheses can be omitted:

```js
const squareSingleParameter = a => {
  return a * a;
};
squareSingleParameter(5); // 25
```

For a single expression, omit the braces and `return` and use an implicit return:

```js
const square = a => a * a;
square(5); // 25
```

The boundary input `square(0)` returns `0`, showing that zero is a valid argument and that the concise body returns the multiplication result without a separate `return` statement:

```js
const square = a => a * a;
square(0); // 0
```

For JavaScript `Number` inputs, each invocation of `square` performs one fixed-cost multiplication. Its running time is therefore constant, O(1), and its auxiliary space is O(1): it holds one parameter and one result rather than allocating storage that grows with the input. This note is specific to `Number` arithmetic; arbitrarily large `BigInt` operands have size-dependent multiplication costs. This is an operation/type explanation, not a benchmark; the syntax refactoring changes neither the operation count nor the complexity.

## Execution context

The main difference between arrow functions and regular functions is execution context (i.e. the value of `this`). Technically speaking, most other differences often mentioned either stem from this one or are side effects of it.

In a regular function, `this` is dynamic and depends on how the function was invoked:

```js
function simple() { return this; }
const object = {
  method() { return this; }
};
class Class {
  classMethod() { console.log(this); }
}
const instance = new Class();

simple();                   // `this` refers to the global object
new simple();               // `this` refers to the newly created instance

object.method();            // `this` refers to `object`
simple.call(object);        // `this` refers to `object`

instance.classMethod();     // `this` refers to `instance`
setTimeout(
  instance.classMethod, 0   // `this` refers to the global object
);
```

Arrow functions, unlike regular ones, don't define their own execution context therefore `this` inside an arrow function always refers to the lexical `this` (i.e. the scope in which the arrow function was defined).

```js
const simple = () => this;
const object = {
  method: () => this
};
class Class {
  classMethod = () => { console.log(this); }
}
const instance = new Class();

simple();                   // `this` refers to the global object
new simple();               // Uncaught TypeError: simple is not a constructor

object.method();            // `this` refers to the global object
simple.call(object);        // `this` refers to the global object

instance.classMethod();     // `this` refers to `instance`
setTimeout(
  instance.classMethod, 0   // `this` refers to `instance`
);
```

As you can see from these examples, there's a difference in how constructors work due to the execution context and how it's resolved. Regular functions can be used as constructors in contrast to arrow functions which will throw a `TypeError` instead.

Moreover, arrow functions and regular functions present some differences when used to define class methods. A regular function method will end up with a different execution context when passed as a callback. This can be handled using `Function.prototype.bind()` or by using an arrow function which doesn't have this issue.

If you want to read more about the `this` keyword, you should check out our [previous article on the subject](/js/s/this).
