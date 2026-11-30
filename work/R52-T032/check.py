import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARTICLE = ROOT / 'content/snippets/js/s/prevent-string-being-escaped.md'
OUT_DIR = Path(__file__).resolve().parent


def extract_js_block(markdown_text: str) -> str:
    match = re.search(r'```js\s*\n(.*?)\n```', markdown_text, re.S)
    if not match:
        raise SystemExit(f'Could not find js code block in {ARTICLE}')
    return match.group(1)


def extract_published_comments(example_code: str) -> dict[str, str]:
    expected: dict[str, str] = {}
    for line in example_code.splitlines():
        m = re.match(r"^\s*const\s+(\w+)\s*=.*?//\s*('(?:\\.|[^'])*')", line)
        if m:
            expected[m.group(1)] = m.group(2)
    return expected


def run_node(source_text: str) -> subprocess.CompletedProcess[str]:
    example_block = extract_js_block(source_text)
    published = extract_published_comments(example_block)

    runner = f"""import assert from 'node:assert/strict';
import vm from 'node:vm';

{example_block}

const published = {json.dumps(published)};
const actual = {{
  path,
  unescapedPath,
  emptyRaw,
  cookedNewline,
  rawNewline,
}};

for (const [key, expr] of Object.entries(published)) {{
  const expectedVal = vm.runInThisContext('(' + expr + ')');
  assert.strictEqual(actual[key], expectedVal, `Mismatch for ${{key}}`);
}}

assert.strictEqual(path, 'C:webindex.html');
assert.strictEqual(path.length, 15);
assert.strictEqual(unescapedPath, 'C:\\\\web\\\\index.html');
assert.strictEqual(unescapedPath.length, 17);
assert.strictEqual(emptyRaw, '');
assert.strictEqual(cookedNewline, '\\n');
assert.strictEqual(cookedNewline.length, 1);
assert.strictEqual(rawNewline, '\\\\n');
assert.strictEqual(rawNewline.length, 2);

console.log(JSON.stringify({{
  actual,
  lengths: {{
    path: path.length,
    unescapedPath: unescapedPath.length,
    emptyRaw: emptyRaw.length,
    cookedNewline: cookedNewline.length,
    rawNewline: rawNewline.length,
  }},
  published,
}}));
"""
    return subprocess.run(
        ['node', '--input-type=module', '-e', runner],
        text=True,
        capture_output=True,
    )


def main() -> None:
    source_text = ARTICLE.read_text(encoding='utf-8')
    res = run_node(source_text)
    if res.returncode != 0:
        sys.stderr.write(res.stdout + res.stderr)
        raise SystemExit(res.returncode)

    parsed = json.loads(res.stdout.strip())

    # Deliberate wrong-result probe: alter expected comment in the extracted article
    wrong_source = source_text.replace("'C:webindex.html'", "'C:web.html'", 1)
    if wrong_source == source_text:
        raise SystemExit('Could not construct deliberate wrong-result probe')
    wrong_res = run_node(wrong_source)
    if wrong_res.returncode == 0:
        raise SystemExit('Deliberate wrong-result check unexpectedly passed!')

    node_ver = subprocess.run(['node', '--version'], check=True, text=True, capture_output=True).stdout.strip()
    npm_ver = subprocess.run(['npm', '--version'], check=True, text=True, capture_output=True).stdout.strip()

    evidence = {
        'task': 'R52-T032',
        'article': str(ARTICLE.relative_to(ROOT)),
        'inputs': {
            'worked_template': r'C:\web\index.html',
            'empty_template': '',
            'newline_template': r'\n',
        },
        'expected': {
            'path': 'C:webindex.html',
            'unescapedPath': 'C:\\web\\index.html',
            'emptyRaw': '',
            'cookedNewline': '\n',
            'rawNewline': '\\n',
        },
        'actual': parsed['actual'],
        'lengths': parsed['lengths'],
        'published_comments': parsed['published'],
        'deliberate_wrong_result_exit_code': wrong_res.returncode,
        'tools': {
            'node': node_ver,
            'npm': npm_ver,
            'python': sys.version.split()[0],
        },
    }
    (OUT_DIR / 'results.json').write_text(json.dumps(evidence, indent=2) + '\n', encoding='utf-8')
    print('R52-T032 assertions passed (deliberate wrong-result exit code:', wrong_res.returncode, ')')


if __name__ == '__main__':
    main()
