import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARTICLE = ROOT / 'content/snippets/js/s/caesar-cipher.md'
OUT_DIR = Path(__file__).resolve().parent


def extract_js_blocks(markdown_text: str) -> list[str]:
    blocks = re.findall(r'```js\s*\n(.*?)\n```', markdown_text, re.S)
    if len(blocks) < 2:
        raise SystemExit(f'Expected 2 js code blocks in {ARTICLE}, found {len(blocks)}')
    return blocks


def extract_published_comments(code: str) -> dict[str, str]:
    expected: dict[str, str] = {}
    for line in code.splitlines():
        m = re.match(r"^\s*const\s+(\w+)\s*=.*?//\s*('(?:\\.|[^'])*')", line)
        if m:
            expected[m.group(1)] = m.group(2)
    return expected


def run_node(source_text: str) -> subprocess.CompletedProcess[str]:
    blocks = extract_js_blocks(source_text)
    primary_block, lookup_block = blocks[0], blocks[1]
    published = {
        **extract_published_comments(primary_block),
        **extract_published_comments(lookup_block),
    }

    runner = f"""import assert from 'node:assert/strict';
import vm from 'node:vm';

{primary_block}

{lookup_block}

const published = {json.dumps(published)};
const actual = {{
  enc23,
  encNeg3,
  dec23,
  decNeg3,
  zeroShift,
  emptyInput,
  nonLatinOnly,
  lookupEnc23,
  lookupEncNeg3,
  lookupDec23,
  lookupZero,
  lookupEmpty,
  lookupNonLatin,
}};

for (const [key, expr] of Object.entries(published)) {{
  const expectedVal = vm.runInThisContext('(' + expr + ')');
  assert.strictEqual(actual[key], expectedVal, `Mismatch for ${{key}}`);
}}

assert.strictEqual(enc23, 'Ebiil Tloia!');
assert.strictEqual(encNeg3, 'Ebiil Tloia!');
assert.strictEqual(dec23, 'Hello World!');
assert.strictEqual(decNeg3, 'Hello World!');
assert.strictEqual(zeroShift, 'Hello World!');
assert.strictEqual(emptyInput, '');
assert.strictEqual(nonLatinOnly, '123!');

assert.strictEqual(lookupEnc23, enc23);
assert.strictEqual(lookupEncNeg3, encNeg3);
assert.strictEqual(lookupDec23, dec23);
assert.strictEqual(lookupZero, zeroShift);
assert.strictEqual(lookupEmpty, emptyInput);
assert.strictEqual(lookupNonLatin, nonLatinOnly);
assert.strictEqual(
  caesarCipherLookup('Ebiil Tloia!', -3, true),
  caesarCipher('Ebiil Tloia!', -3, true)
);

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

    # Deliberate wrong-result probe: alter expected output comment in article
    wrong_source = source_text.replace("'Ebiil Tloia!'", "'Wrong Cipher!'", 1)
    if wrong_source == source_text:
        raise SystemExit('Could not construct deliberate wrong-result probe')
    wrong_res = run_node(wrong_source)
    if wrong_res.returncode == 0:
        raise SystemExit('Deliberate wrong-result check unexpectedly passed!')

    node_ver = subprocess.run(['node', '--version'], check=True, text=True, capture_output=True).stdout.strip()
    npm_ver = subprocess.run(['npm', '--version'], check=True, text=True, capture_output=True).stdout.strip()

    evidence = {
        'task': 'R52-T033',
        'article': str(ARTICLE.relative_to(ROOT)),
        'inputs': {
            'worked_plaintext': 'Hello World!',
            'worked_shifts': [23, -3],
            'worked_ciphertext': 'Ebiil Tloia!',
            'boundary_zero_shift': ['Hello World!', 0],
            'boundary_empty': ['', 5],
            'boundary_non_latin': ['123!', 5],
        },
        'expected': {
            'enc23': 'Ebiil Tloia!',
            'encNeg3': 'Ebiil Tloia!',
            'dec23': 'Hello World!',
            'decNeg3': 'Hello World!',
            'zeroShift': 'Hello World!',
            'emptyInput': '',
            'nonLatinOnly': '123!',
            'lookupEnc23': 'Ebiil Tloia!',
            'lookupEncNeg3': 'Ebiil Tloia!',
            'lookupDec23': 'Hello World!',
            'lookupZero': 'Hello World!',
            'lookupEmpty': '',
            'lookupNonLatin': '123!',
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
    print('R52-T033 assertions passed (deliberate wrong-result exit code:', wrong_res.returncode, ')')


if __name__ == '__main__':
    main()
