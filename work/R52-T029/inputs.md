# R52-T029 test inputs

- Worked example: `square(5)` -> `25`.
- Boundary example: `square(0)` -> `0`.
- Mutant: replace multiplication with addition (`a => a + a`); `square(5)` becomes `10`, so the expected-result check must fail.

The example is a fixed-cost language concept: every call performs one multiplication and uses constant auxiliary storage. No timing benchmark is appropriate for this introductory function.
