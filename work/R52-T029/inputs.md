# R52-T029 test inputs

- Worked input: `square(5)`, expected result `25`.
- Boundary input: `square(0)`, expected result `0`; the boundary code fence contains its own concise arrow function and can run independently.
- Wrong-result mutant: replace multiplication with addition (`a => a + a`). It returns `10` for input `5`, so the checker must reject it.

This is a fixed-cost JavaScript `Number` example: each call performs one multiplication with constant auxiliary storage. No timing benchmark is claimed.
