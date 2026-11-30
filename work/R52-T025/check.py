import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARTICLE = ROOT / 'content/snippets/js/s/callbacks.md'
source = ARTICLE.read_text()
section = source.split('## Synchronous callbacks', 1)[1].split('## Asynchronous callbacks', 1)[0]
match = re.search(r'```js\s*\n(.*?)\n```', section, re.S)
if not match:
    raise SystemExit('Could not find the synchronous callback example')
example = match.group(1)
runner = "import assert from 'node:assert/strict';\n" + example + "\nconst emptyResult = [].map(doublePlusOne);\nassert.deepEqual(results, [3, 5, 7]);\nassert.deepEqual(emptyResult, []);\nconsole.log(JSON.stringify({ inputs: nums, expected: [3, 5, 7], actual: results, boundary: { input: [], expected: [], actual: emptyResult } }));\n"
run = subprocess.run(['node', '--input-type=module', '-e', runner], text=True, capture_output=True)
if run.returncode:
    sys.stderr.write(run.stdout + run.stderr)
    raise SystemExit(run.returncode)
actual = json.loads(run.stdout)
result = {
    **actual,
    'node': subprocess.run(['node', '--version'], check=True, text=True, capture_output=True).stdout.strip(),
    'python': sys.version.split()[0],
}
(ROOT / 'work/R52-T025/results.json').write_text(json.dumps(result, indent=2) + '\n')
print('R52-T025 assertions passed')
