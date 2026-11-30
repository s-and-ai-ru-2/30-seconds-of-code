import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARTICLE = ROOT / 'content/snippets/js/s/eslint-prettier-configuration.md'
source = ARTICLE.read_text()
version_anchor = source.index('You can record the tested versions')
version_match = re.search(r'```js\s*\n(.*?)\n```', source[version_anchor:], re.S)
parser_anchor = source.index('The smallest valid parser setup')
parser_match = re.search(r'```js\s*\n(.*?)\n```', source[parser_anchor:], re.S)
if not version_match or not parser_match:
    raise SystemExit('Could not find the version and parser options examples')
version_example = version_match.group(1)
parser_example = parser_match.group(1)
runner = "import assert from 'node:assert/strict';\n" + version_example + '\n' + parser_example + """
const expectedVersions = { eslint: '9.24.0', prettier: '3.5.3' };
const expectedParserOptions = { ecmaVersion: 2025, sourceType: 'module' };
assert.deepEqual(packageVersions, expectedVersions);
assert.deepEqual(parserOptions, expectedParserOptions);
console.log(JSON.stringify({
  inputs: { packageVersions, parserOptions },
  expected: { packageVersions: expectedVersions, parserOptions: expectedParserOptions },
  actual: { packageVersions, parserOptions }
}));
"""
run = subprocess.run(['node', '--input-type=module', '-e', runner], text=True, capture_output=True)
if run.returncode:
    sys.stderr.write(run.stdout + run.stderr)
    raise SystemExit(run.returncode)
actual = json.loads(run.stdout)
result = {
    **actual,
    'precondition': 'The listed package versions reproduce the tested setup; parser options must match the syntax and module format in the files being linted.',
    'node': subprocess.run(['node', '--version'], check=True, text=True, capture_output=True).stdout.strip(),
    'python': sys.version.split()[0],
}
(ROOT / 'work/R52-T022/results.json').write_text(json.dumps(result, indent=2) + '\n')
print('R52-T022 assertions passed')
