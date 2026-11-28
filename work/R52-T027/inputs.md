# R52-T027 test inputs

- Worked literal input: 'abc'; expected regexp.test('abc') to return true.
- Fixture inputs: ['abc', 'ab', 'xabc', 'abcd']; expected mapped results [true, false, false, false].
- Boundary input: the empty string ''; expected false.
- Deliberate mutant: replace /^abc$/ with /abc/. The unanchored pattern also matches xabc and abcd, producing [true, false, true, true]. The checker must detect the changed fixture output.

The checker extracts both JavaScript code fences from the Exact string match section of the Markdown source and executes those extracted examples with Node.js. It does not run a separately retyped copy.
