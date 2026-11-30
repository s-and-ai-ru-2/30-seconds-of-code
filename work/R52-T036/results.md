# R52-T036 check results

- Command: `python3 work/R52-T036/check.py`
- Python: 3.12.14
- Node.js: v24.22.3
- Inputs: `someCondition = true`; boundary condition `true` selecting `0`
- Expected stdout: `10\n0\n`
- Actual stdout: `10\n0\n`
- Result: pass
- `npm run build`: not run; this local checkout contains only the assigned snippet directory, not the site build inputs.
- Page render: not run; the site build inputs are not present in this sparse checkout.
