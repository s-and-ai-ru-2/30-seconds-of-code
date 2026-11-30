---
title: Prevent a string from being escaped in JavaScript
shortTitle: Prevent string escaping
language: javascript
tags: [string]
cover: glass-blowing
excerpt: Strings in JavaScript can be escaped in various ways. But how do you prevent a string from being escaped? Here's a handy trick for that.
listed: true
dateModified: 2021-06-17
---

By default, when JavaScript sees an escape character (`\`), it will escape the character after it. However, there are cases where you might not want this behavior (e.g. when you want to store a Windows path as a string). For these cases, you can use a template literal and the `String.raw()` tag function:

```js
const path = `C:\web\index.html`; // 'C:webindex.html'

const unescapedPath = String.raw`C:\web\index.html`; // 'C:\\web\\index.html'

// Boundary cases: empty template and single escape sequence
const emptyRaw = String.raw``;        // ''
const cookedNewline = `\n`;           // '\n' (length 1)
const rawNewline = String.raw`\n`;    // '\\n' (length 2)
```

`String.raw()` only keeps backslashes literal when used as a template tag. The tag reads the template object's `raw` strings before JavaScript cooks escape sequences. In the untagged template `` `C:\web\index.html` ``, `\w` and `\i` drop their backslashes, giving `'C:webindex.html'` (length `15`). With `String.raw`, both backslashes remain, giving length `17`. An empty template `` String.raw`` `` returns `''`, while `` String.raw`\n` `` keeps `\` and `n` as two characters instead of one newline. Because the input is still a template literal, `${...}` expressions interpolate and a trailing `\` would escape the closing backtick.
