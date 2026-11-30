# R52-T040 check results

- Command: `python3 work/R52-T040/check.py`
- Python: 3.12.14
- Node.js: v24.22.3
- Inputs: `b=[1, 2]`; boundary `b=[]`
- Expected stdout: `[{"a":true,"b":1},{"a":true,"b":2}]\n[]\n`
- Actual stdout: `[{"a":true,"b":1},{"a":true,"b":2}]\n[]\n`
- One-operation mutant: replace the mapped value with `rest[key]`
- Mutant output: `[{"a":true},{"a":true}]\n[]\n`
- Result: pass; the test detects the mutant
- `npm run build`: not run; this local checkout contains only the assigned snippet directory, not the site build inputs.
- Page render: not run; the site build inputs are not present in this sparse checkout.
