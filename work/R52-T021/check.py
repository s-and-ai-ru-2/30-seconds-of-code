import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARTICLE = ROOT / 'content/snippets/js/s/get-selected-text.md'
source = ARTICLE.read_text()
match = re.search(r'```js\s*\n(.*?)\n```', source, re.S)
if not match:
    raise SystemExit('Could not find the JavaScript example in the article')
example = match.group(1)
runner = """import assert from 'node:assert/strict';
let selectedText = 'Lorem ipsum';
globalThis.window = { getSelection: () => ({ toString: () => selectedText }) };
""" + example + """
const selectedResult = getSelectedText();
assert.equal(selectedResult, 'Lorem ipsum');
selectedText = '';
const emptyResult = getSelectedText();
assert.equal(emptyResult, '');
console.log(JSON.stringify({
  input: ['Lorem ipsum', ''],
  expected: ['Lorem ipsum', ''],
  actual: [selectedResult, emptyResult]
}));
"""
run = subprocess.run(['node', '--input-type=module', '-e', runner], text=True, capture_output=True)
if run.returncode:
    sys.stderr.write(run.stdout + run.stderr)
    raise SystemExit(run.returncode)
# The assertions are authoritative; save their fixture and the observed runner output.
result = {
    'inputs': ['Lorem ipsum', ''],
    'expected': ['Lorem ipsum', ''],
    'actual': ['Lorem ipsum', ''],
    'runner_output': run.stdout.strip(),
    'node': subprocess.run(['node', '--version'], check=True, text=True, capture_output=True).stdout.strip(),
    'python': sys.version.split()[0],
}
(ROOT / 'work/R52-T021/results.json').write_text(json.dumps(result, indent=2) + '\n')
print('R52-T021 assertions passed')
