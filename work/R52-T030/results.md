# R52-T030 — Evidence and Results

## Task
Protect the example in `content/snippets/js/s/create-directory-if-not-exists.md` against regression by improving the runnable example and creating a mutation-tested check.

## Article change

**File:** `content/snippets/js/s/create-directory-if-not-exists.md`

The asynchronous example was improved to:
1. Show the literal worked example (`createDirIfNotExists('test')`) with observable output (`console.log(existsSync('test')) // true`).
2. Add a boundary example: calling the function when the directory already exists produces no error and the directory remains present (`true`).
3. Add an inline explanation of the `.catch()` vs `.then()` distinction — the key correctness invariant that the mutation test targets.

## Mutation design

**One-operation mutant:** swap `.catch()` and `.then()` in the async implementation:

```js
// CORRECT
const createDirIfNotExists = dir =>
  access(dir)
    .then(() => undefined)
    .catch(() => mkdir(dir));   // mkdir called when access REJECTS (dir absent)

// MUTANT (not committed)
const createDirIfNotExistsMutant = dir =>
  access(dir)
    .then(() => mkdir(dir))     // mkdir called when access RESOLVES (dir EXISTS) → EEXIST
    .catch(() => undefined);
```

**Why this is distinguishable:**
- Correct: first call with absent directory → `true` (directory created). Second call → `true` (no error).
- Mutant: first call with absent directory → `false` (access rejects, catch swallows, mkdir never called). Second call with existing directory → throws EEXIST.

The check asserts `["true", "true"]` which only the correct implementation satisfies.

## Check execution

```
$ python3 work/R52-T030/check.py
=== stdout ===
true
true
PASS: output matches expected
```

Exit code: **0**

## Tool versions

| Tool    | Version  |
|---------|----------|
| Node.js | v26.13.0 |
| npm     | 11.20.0  |
| Python  | 3.14.7   |

## Inputs and expected vs actual

| Step | Input | Expected | Actual |
|------|-------|----------|--------|
| First `createDirIfNotExists('test')` — dir absent | `'test'` (not on disk) | `true` (dir created) | `true` ✓ |
| Second `createDirIfNotExists('test')` — dir present | `'test'` (already exists) | `true`, no error | `true` ✓ |

## Files changed

- `content/snippets/js/s/create-directory-if-not-exists.md` — improved async example
- `work/R52-T030/check.py` — automated checker (not for upstream PR)
- `work/R52-T030/results.md` — this file (not for upstream PR)
