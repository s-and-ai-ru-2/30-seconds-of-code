import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARTICLE = ROOT / 'content/snippets/js/s/tf-idf-inverted-index.md'
source = ARTICLE.read_text()
section = source.split('## Tokenization', 1)[1].split('## Stopword removal', 1)[0]
match = re.search(r'```js\s*\n(.*?)\n```', section, re.S)
if not match:
    raise SystemExit('Could not find the tokenization example')
example = match.group(1)
runner = "import assert from 'node:assert/strict';\n" + example + """
const cases = [
  ['empty', '', []],
  ['punctuation', '!!! ...', []],
  ['one-character tokens', 'a I x', []],
  ['mixed case', 'Alpha,,BETA', ['alpha', 'beta']],
  ['hyphens and apostrophes', "state-of-the-art can't", ['state-of-the-art', "can't"]],
];
const variations = cases.map(([name, input, expected]) => {
  const actual = tokenize(input);
  assert.deepEqual(actual, expected, name);
  assert.ok(actual.every(token => token.length >= 2 && token === token.toLowerCase()));
  return { name, input, expected, actual };
});
const fixtureExpected = ['the', 'quick', 'brown', 'fox', 'jumps', 'over', 'the', 'lazy', 'dog'];
assert.deepEqual(tokens, fixtureExpected, 'article fixture');
assert.ok(tokens.every(token => token.length >= 2 && token === token.toLowerCase()));
console.log(JSON.stringify({
  fixture: { input: text, expected: fixtureExpected, actual: tokens },
  variations
}));
"""
run = subprocess.run(['node', '--input-type=module', '-e', runner], text=True, capture_output=True)
if run.returncode:
    sys.stderr.write(run.stdout + run.stderr)
    raise SystemExit(run.returncode)
actual = json.loads(run.stdout)
result = {
    **actual,
    'invariant': 'Every returned token has at least two characters and is lowercase; only letters, digits, hyphens, and apostrophes remain.',
    'node': subprocess.run(['node', '--version'], check=True, text=True, capture_output=True).stdout.strip(),
    'python': sys.version.split()[0],
}
(ROOT / 'work/R52-T024/results.json').write_text(json.dumps(result, indent=2) + '\n')
print('R52-T024 assertions passed')
