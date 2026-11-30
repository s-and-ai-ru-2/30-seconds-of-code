---
title: Implement the Caesar cipher in JavaScript
shortTitle: Caesar cipher
language: javascript
tags: [algorithm,string]
cover: waves-from-above
excerpt: The Caesar cipher is a simple substitution cipher, which can be easily implemented with a few lines of JavaScript code.
listed: true
dateModified: 2023-12-17
---

## Definition

The [Caesar cipher](https://en.wikipedia.org/wiki/Caesar_cipher) is a simple **substitution cipher**, in which each letter is replaced by another letter a fixed number of positions down the alphabet. For example, with a left shift of `3`, `D` would be replaced by `A`, `E` would become `B`, and so on.

## Implementation

> [!NOTE]
>
> The following implementation only works for **Latin letters** (`A` to `Z` and `a` to `z`), ignoring all other characters.

Depending on the **mode** (decided by the `decrypt` parameter), the cipher either adds or subtracts the `shift` from the character code of each letter, wrapping around the alphabet as needed. This is achieved by using the modulo operator (`%`) and the ternary operator (`?`).

Then, using the spread operator (`...`) and `Array.prototype.map()`, the algorithm **iterates over the letters** of the given string. For each letter, it **converts it to its character code** using `String.prototype.charCodeAt()`, **applies the shift** and **converts it back to a letter** using `String.fromCharCode()`. If the character code is not in the range `65` (`A`) to `90` (`Z`) or `97` (`a`) to `122` (`z`), it is left as is.

Finally, the letters are **combined into a string** using `Array.prototype.join()`.

```js
const caesarCipher = (str, shift, decrypt = false) => {
  const s = decrypt ? (26 - shift) % 26 : shift;
  const n = s > 0 ? s : 26 + (s % 26);
  return [...str]
    .map((l, i) => {
      const c = str.charCodeAt(i);
      if (c >= 65 && c <= 90)
        return String.fromCharCode(((c - 65 + n) % 26) + 65);
      if (c >= 97 && c <= 122)
        return String.fromCharCode(((c - 97 + n) % 26) + 97);
      return l;
    })
    .join('');
};

const enc23 = caesarCipher('Hello World!', 23);         // 'Ebiil Tloia!'
const encNeg3 = caesarCipher('Hello World!', -3);       // 'Ebiil Tloia!'
const dec23 = caesarCipher('Ebiil Tloia!', 23, true);   // 'Hello World!'
const decNeg3 = caesarCipher('Ebiil Tloia!', -3, true); // 'Hello World!'

// Boundary cases: zero shift, empty string and non-Latin input
const zeroShift = caesarCipher('Hello World!', 0);      // 'Hello World!'
const emptyInput = caesarCipher('', 5);                 // ''
const nonLatinOnly = caesarCipher('123!', 5);           // '123!'
```

## Comparison with alphabet lookup

An alternative implementation replaces the spread array and `String.fromCharCode()` arithmetic with a pre-rotated alphabet lookup and `String.prototype.replace()`.

```js
const caesarCipherLookup = (str, shift, decrypt = false) => {
  const upper = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
  const lower = 'abcdefghijklmnopqrstuvwxyz';
  const n = (((decrypt ? -shift : shift) % 26) + 26) % 26;
  const shiftedUpper = upper.slice(n) + upper.slice(0, n);
  const shiftedLower = lower.slice(n) + lower.slice(0, n);

  return str.replace(/[A-Za-z]/g, char => {
    const upperIndex = upper.indexOf(char);
    if (upperIndex !== -1) return shiftedUpper[upperIndex];
    return shiftedLower[lower.indexOf(char)];
  });
};

const lookupEnc23 = caesarCipherLookup('Hello World!', 23);         // 'Ebiil Tloia!'
const lookupEncNeg3 = caesarCipherLookup('Hello World!', -3);       // 'Ebiil Tloia!'
const lookupDec23 = caesarCipherLookup('Ebiil Tloia!', 23, true);   // 'Hello World!'
const lookupZero = caesarCipherLookup('Hello World!', 0);           // 'Hello World!'
const lookupEmpty = caesarCipherLookup('', 5);                      // ''
const lookupNonLatin = caesarCipherLookup('123!', 5);               // '123!'
```

On `'Hello World!'` (`12` characters) with shift `23`, both functions compute normalized offset `n = 23` and return `'Ebiil Tloia!'`. `caesarCipher` spreads the string into a `12`-element array, runs `.map()` `12` times (including `' '` and `'!'`) to allocate a second `12`-element array and joins it. `caesarCipherLookup` builds `shiftedUpper` (`'XYZABCDEFGHIJKLMNOPQRSTUVW'`) and `shiftedLower` once, skips non-Latin characters and invokes its callback only `10` times without intermediate character arrays.

> [!CAUTION]
>
> The Caesar cipher is one of the easiest ciphers to break. **Do not use it for sensitive data.**
