# R52-T039 check results

- Command: `python3 work/R52-T039/check.py`
- Python: 3.12.14
- Node.js: v24.22.3
- Experiment: start schedules one frame; firing it schedules one successor; stop removes the successor.
- Expected: `{"afterStart":1,"afterOneFrame":1,"afterStop":0,"callbacks":1}`
- Actual: `{"afterStart":1,"afterOneFrame":1,"afterStop":0,"callbacks":1}`
- Result: pass
- `npm run build`: not run; this local checkout contains only the assigned snippet directory, not the site build inputs.
- Page render: not run; the site build inputs are not present in this sparse checkout.
