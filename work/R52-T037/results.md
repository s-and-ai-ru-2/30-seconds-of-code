# R52-T037 check results

- Command: `python3 work/R52-T037/check.py`
- Python: 3.12.14
- Node.js: v24.22.3
- Inputs: `(1, 1)` to `(2, 3)`; boundary `(4, -2)` to `(4, -2)`
- Expected stdout: `2.23606797749979\n0\n`
- Actual stdout: `2.23606797749979\n0\n`
- Result: pass
- `npm run build`: not run; this local checkout contains only the assigned snippet directory, not the site build inputs.
- Page render: not run; the site build inputs are not present in this sparse checkout.
