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
console.log('deliberately wrong');           // 'first'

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
