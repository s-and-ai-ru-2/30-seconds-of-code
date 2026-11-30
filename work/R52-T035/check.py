import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARTICLE = ROOT / 'content/snippets/js/s/smallfuck-interpreter.md'
OUT_DIR = Path(__file__).resolve().parent


def extract_js_blocks(markdown_text: str) -> list[str]:
    blocks = re.findall(r'```js\s*\n(.*?)\n```', markdown_text, re.S)
    if len(blocks) < 2:
        raise SystemExit(f'Expected at least 2 js code blocks in {ARTICLE}, found {len(blocks)}')
    return blocks


def extract_published_comments(example_code: str) -> dict[str, str]:
    expected: dict[str, str] = {}
    for line in example_code.splitlines():
        m = re.match(r"^\s*const\s+(\w+)\s*=.*?//\s*('(?:\\.|[^'])*')", line)
        if m:
            expected[m.group(1)] = m.group(2)
    return expected


def run_node(source_text: str) -> subprocess.CompletedProcess[str]:
    blocks = extract_js_blocks(source_text)
    impl_block = blocks[-2]
    example_block = blocks[-1]
    published = extract_published_comments(example_block)

    runner = f"""import assert from 'node:assert/strict';
import vm from 'node:vm';

{impl_block}

{example_block}

const published = {json.dumps(published)};
const actual = {{
  workedSimple,
  workedSkipLoop,
  workedRightLeft,
  workedNested1,
  workedNested2,
  workedBitOpt,
  leftOutOfBounds,
  rightOutOfBounds,
  emptyCode,
  emptyTape,
  commentsOnly,
}};

for (const [key, expr] of Object.entries(published)) {{
  const expectedVal = vm.runInThisContext('(' + expr + ')');
  assert.strictEqual(actual[key], expectedVal, `Mismatch for ${{key}}`);
}}

assert.strictEqual(workedSimple, '11111111');
assert.strictEqual(workedSkipLoop, '000');
assert.strictEqual(workedRightLeft, '100');
assert.strictEqual(workedNested1, '01100');
assert.strictEqual(workedNested2, '10101');
assert.strictEqual(workedBitOpt, '011');
assert.strictEqual(leftOutOfBounds, '00');
assert.strictEqual(rightOutOfBounds, '00');
assert.strictEqual(emptyCode, '101');
assert.strictEqual(emptyTape, '');
assert.strictEqual(commentsOnly, '101');

// Direct unit checks on boundCheck and codeCompleteCheck anchors
assert.strictEqual(boundCheck(2)(-1), true);
assert.strictEqual(boundCheck(2)(0), false);
assert.strictEqual(boundCheck(2)(1), false);
assert.strictEqual(boundCheck(2)(2), true);
assert.strictEqual(codeCompleteCheck(0)(0), true);
assert.strictEqual(codeCompleteCheck(3)(2), false);
assert.strictEqual(codeCompleteCheck(3)(3), true);

console.log(JSON.stringify({{
  actual,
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

    # Deliberate wrong-result probe: alter expected output comment in the checked example
    wrong_source = source_text.replace(
        "const workedSimple = smallfuckInterpreter('*>*>>*>>>*>*', '00101100');  // '11111111'",
        "const workedSimple = smallfuckInterpreter('*>*>>*>>>*>*', '00101100');  // '00000000'",
        1,
    )
    if wrong_source == source_text:
        raise SystemExit('Could not construct deliberate wrong-result probe')
    wrong_res = run_node(wrong_source)
    if wrong_res.returncode == 0:
        raise SystemExit('Deliberate wrong-result check unexpectedly passed!')

    node_ver = subprocess.run(['node', '--version'], check=True, text=True, capture_output=True).stdout.strip()
    npm_ver = subprocess.run(['npm', '--version'], check=True, text=True, capture_output=True).stdout.strip()

    evidence = {
        'task': 'R52-T035',
        'article': str(ARTICLE.relative_to(ROOT)),
        'inputs': {
            'workedSimple': ['*>*>>*>>>*>*', '00101100'],
            'workedSkipLoop': ['[[]*>*>*>]', '000'],
            'workedRightLeft': ['*>[[]*>]<*', '100'],
            'workedNested1': ['[*>[>*>]>]', '11001'],
            'workedNested2': ['[>[*>*>*>]>]', '10110'],
            'workedBitOpt': ['**>*>*>**', '000'],
            'leftOutOfBounds': ['<*', '00'],
            'rightOutOfBounds': ['>>*', '00'],
            'emptyCode': ['', '101'],
            'emptyTape': ['*', ''],
            'commentsOnly': ['abc', '101'],
        },
        'expected': {
            'workedSimple': '11111111',
            'workedSkipLoop': '000',
            'workedRightLeft': '100',
            'workedNested1': '01100',
            'workedNested2': '10101',
            'workedBitOpt': '011',
            'leftOutOfBounds': '00',
            'rightOutOfBounds': '00',
            'emptyCode': '101',
            'emptyTape': '',
            'commentsOnly': '101',
        },
        'actual': parsed['actual'],
        'published_comments': parsed['published'],
        'deliberate_wrong_result_exit_code': wrong_res.returncode,
        'tools': {
            'node': node_ver,
            'npm': npm_ver,
            'python': sys.version.split()[0],
        },
    }
    (OUT_DIR / 'results.json').write_text(json.dumps(evidence, indent=2) + '\n', encoding='utf-8')
    print('R52-T035 assertions passed (deliberate wrong-result exit code:', wrong_res.returncode, ')')


if __name__ == '__main__':
    main()
