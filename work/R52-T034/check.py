import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARTICLE = ROOT / 'content/snippets/js/s/nth-number-root.md'
OUT_DIR = Path(__file__).resolve().parent


def extract_js_block(markdown_text: str) -> str:
    match = re.search(r'```js\s*\n(.*?)\n```', markdown_text, re.S)
    if not match:
        raise SystemExit(f'Could not find js code block in {ARTICLE}')
    return match.group(1)


def extract_published_comments(code: str) -> dict[str, str]:
    expected: dict[str, str] = {}
    for line in code.splitlines():
        m = re.match(r'^\s*const\s+(\w+)\s*=.*?//\s*([0-9.+\-eE]+)\s*$', line)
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
  fifthRoot,
  zeroRoot,
  firstRoot,
  unitRoot,
}};

for (const [key, expr] of Object.entries(published)) {{
  const expectedVal = vm.runInThisContext('(' + expr + ')');
  assert.strictEqual(actual[key], expectedVal, `Mismatch for ${{key}}`);
}}

assert.strictEqual(fifthRoot, 2);
assert.strictEqual(zeroRoot, 0);
assert.strictEqual(firstRoot, 9);
assert.strictEqual(unitRoot, 1);

// Test invariant on fixture plus 7 bounded variations
const variations = [
  [32, 5],
  [0, 5],
  [9, 1],
  [1, 7],
  [81, 2],
  [27, 3],
  [2, 2],
  [1000, 3],
  [0.25, 2],
];

const invariantResults = variations.map(([x, n]) => {{
  const r = nthRoot(x, n);
  const reconstructed = Math.pow(r, n);
  const error = Math.abs(reconstructed - x);
  const bound = 1e-12 * Math.max(1, Math.abs(x));
  assert.ok(Number.isFinite(r) && r >= 0, `Non-negative finite root failed for (${{x}}, ${{n}})`);
  assert.ok(error <= bound, `Inverse-power invariant failed for (${{x}}, ${{n}}): error=${{error}} > bound=${{bound}}`);
  return {{ x, n, r, reconstructed, error, bound }};
}});

console.log(JSON.stringify({{
  actual,
  published,
  invariantResults,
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

    # Deliberate wrong-result probe: alter expected output comment in article
    wrong_source = source_text.replace('// 2', '// 3', 1)
    if wrong_source == source_text:
        raise SystemExit('Could not construct deliberate wrong-result probe')
    wrong_res = run_node(wrong_source)
    if wrong_res.returncode == 0:
        raise SystemExit('Deliberate wrong-result check unexpectedly passed!')

    node_ver = subprocess.run(['node', '--version'], check=True, text=True, capture_output=True).stdout.strip()
    npm_ver = subprocess.run(['npm', '--version'], check=True, text=True, capture_output=True).stdout.strip()

    evidence = {
        'task': 'R52-T034',
        'article': str(ARTICLE.relative_to(ROOT)),
        'inputs': {
            'fixture': [32, 5],
            'boundaries': [[0, 5], [9, 1], [1, 7]],
            'invariant_variations': [[32, 5], [0, 5], [9, 1], [1, 7], [81, 2], [27, 3], [2, 2], [1000, 3], [0.25, 2]],
        },
        'expected': {
            'fifthRoot': 2,
            'zeroRoot': 0,
            'firstRoot': 9,
            'unitRoot': 1,
        },
        'actual': parsed['actual'],
        'published_comments': parsed['published'],
        'invariant_results': parsed['invariantResults'],
        'deliberate_wrong_result_exit_code': wrong_res.returncode,
        'tools': {
            'node': node_ver,
            'npm': npm_ver,
            'python': sys.version.split()[0],
        },
    }
    (OUT_DIR / 'results.json').write_text(json.dumps(evidence, indent=2) + '\n', encoding='utf-8')
    print('R52-T034 assertions passed (deliberate wrong-result exit code:', wrong_res.returncode, ')')


if __name__ == '__main__':
    main()
