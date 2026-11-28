# R52-T030 check evidence

- Worked input: `createDirIfNotExists('test')`
- Expected: creates the literal `test` directory; a second call resolves to `undefined`
- Boundary input: an existing accessible regular file named `existing-file` containing `content`
- Expected: the file remains a regular file and its contents remain unchanged
- Mutant: replace `.catch(() => mkdir(dir))` with `.catch(() => undefined)`
- Expected mutant result: the missing directory is not created
- The Python checker extracts the two JavaScript fences from the article and executes them with Node.js
- Runtime versions and expected/actual values are recorded in `results.json`
- Site build: not run in the execution environment because a full local checkout and npm dependencies were unavailable
