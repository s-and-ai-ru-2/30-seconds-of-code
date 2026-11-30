import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARTICLE = ROOT / 'content/snippets/js/s/eslint-prettier-configuration.md'
source = ARTICLE.read_text()
anchor = 'The smallest valid parser setup'
start = source.index(anchor)
match = re.search(r'```js\s*\n(.*?)\n```', source[start:], re.S)
if not match:
    raise SystemExit('Could not find the parser options example')
example = match.group(1)
runner = "import assert from 'node:assert/strict';\n" + example + "\nassert.deepEqual(parserOptions, { ecmaVersion: 2025, sourceType: 'module' });\nconsole.log(JSON.stringify({ input: parserOptions, expected: { ecmaVersion: 2025, sourceType: 'module' }, actual: parserOptions }));\n"
run = subprocess.run(['node', '--input-type=module', '-e', runner], text=True, capture_output=True)
if run.returncode:
    sys.stderr.write(run.stdout + run.stderr)
    raise SystemExit(run.returncode)
actual = json.loads(run.stdout)
result = {
    'input': actual['input'],
    'expected': actual['expected'],
    'actual': actual['actual'],
    'precondition': 'The parser options must match the syntax and module format in the files being linted.',
    'package_versions_in_article': {'eslint': '9.24.0', 'prettier': '3.5.3'},
    'node': subprocess.run(['node', '--version'], check=True, text=True, capture_output=True).stdout.strip(),
    'python': sys.version.split()[0],
}
(ROOT / 'work/R52-T022/results.json').write_text(json.dumps(result, indent=2) + '\n')
print('R52-T022 assertions passed')
