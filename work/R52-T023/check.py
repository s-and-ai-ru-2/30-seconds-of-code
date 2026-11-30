import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARTICLE = ROOT / 'content/snippets/js/s/encodeuri-encodeuricomponent.md'
source = ARTICLE.read_text()
section = source.split('## encodeURIComponent()', 1)[1].split('## encodeURI()', 1)[0]
uri_section = source.split('## encodeURI()', 1)[1]
examples = re.findall(r'```js\s*\n(.*?)\n```', section, re.S)
uri_examples = re.findall(r'```js\s*\n(.*?)\n```', uri_section, re.S)
if len(examples) < 2 or not uri_examples:
    raise SystemExit('Could not find both method examples and the URI example')
runner = "import assert from 'node:assert/strict';\n" + '\n'.join(examples) + """
const encodedPart = encodeURIComponent(partOfURL);
const encodedFullURL = encodeURIComponent(fullURL);
const queryString = new URLSearchParams({ value: partOfURL }).toString();
const emptyComponent = encodeURIComponent('');
assert.equal(encodedPart, 'my-page%23with%2Cspeci%40l%26%2F%22characters%22%3F');
assert.equal(encodedFullURL, 'https%3A%2F%2Fmy-website.com%2Fmy-page%3Fquery%3D%22a%25b%22%26user%3D1');
assert.equal(queryString, 'value=my-page%23with%2Cspeci%40l%26%2F%22characters%22%3F');
assert.equal(emptyComponent, '');
console.log(JSON.stringify({
  inputs: { partOfURL, fullURL, queryValue: partOfURL, emptyComponent: '' },
  expected: {
    encodedPart: 'my-page%23with%2Cspeci%40l%26%2F%22characters%22%3F',
    encodedFullURL: 'https%3A%2F%2Fmy-website.com%2Fmy-page%3Fquery%3D%22a%25b%22%26user%3D1',
    queryString: 'value=my-page%23with%2Cspeci%40l%26%2F%22characters%22%3F',
    emptyComponent: ''
  },
  actual: { encodedPart, encodedFullURL, queryString, emptyComponent }
}));
"""
run = subprocess.run(['node', '--input-type=module', '-e', runner], text=True, capture_output=True)
if run.returncode:
    sys.stderr.write(run.stdout + run.stderr)
    raise SystemExit(run.returncode)
uri_runner = "import assert from 'node:assert/strict';\n" + uri_examples[0] + """\nconst encodedPart = encodeURI(partOfURL);\nconst encodedFullURL = encodeURI(fullURL);\nassert.equal(encodedPart, 'my-page#with,speci@l&/%22characters%22?');\nassert.equal(encodedFullURL, 'https://my-website.com/my-page?query=%22a%25b%22&user=1');\nconsole.log(JSON.stringify({ expected: { encodedPart: 'my-page#with,speci@l&/%22characters%22?', encodedFullURL: 'https://my-website.com/my-page?query=%22a%25b%22&user=1' }, actual: { encodedPart, encodedFullURL } }));\n"""
uri_run = subprocess.run(['node', '--input-type=module', '-e', uri_runner], text=True, capture_output=True)
if uri_run.returncode:
    sys.stderr.write(uri_run.stdout + uri_run.stderr)
    raise SystemExit(uri_run.returncode)
actual = json.loads(run.stdout)
uri_actual = json.loads(uri_run.stdout)
actual['uri_method'] = uri_actual
result = {
    **actual,
    'node': subprocess.run(['node', '--version'], check=True, text=True, capture_output=True).stdout.strip(),
    'python': sys.version.split()[0],
}
(ROOT / 'work/R52-T023/results.json').write_text(json.dumps(result, indent=2) + '\n')
print('R52-T023 assertions passed')
