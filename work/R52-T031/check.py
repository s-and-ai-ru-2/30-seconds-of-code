import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARTICLE = ROOT / 'content/snippets/js/s/data-structures-tree.md'
OUT_DIR = Path(__file__).resolve().parent


def extract_js_blocks(markdown_text: str) -> list[str]:
    blocks = re.findall(r'```js\s*\n(.*?)\n```', markdown_text, re.S)
    if len(blocks) < 2:
        raise SystemExit(f'Expected 2 js code blocks in {ARTICLE}, found {len(blocks)}')
    return blocks


def extract_published_comments(example_code: str) -> dict[str, str]:
    """Extract expected literal strings from comments in the published example."""
    expected: dict[str, str] = {}
    lines = example_code.splitlines()
    for idx, line in enumerate(lines):
        m = re.match(r'^\s*const\s+(\w+)\s*=.*?//\s*(.+?)\s*$', line)
        if m:
            expected[m.group(1)] = m.group(2)
            continue
        m_var = re.match(r'^\s*const\s+(\w+)\s*=', line)
        if m_var and idx + 1 < len(lines):
            m_next = re.match(r'^\s*//\s*(.+?)\s*$', lines[idx + 1])
            if m_next:
                expected[m_var.group(1)] = m_next.group(1)
    return expected


def run_node(source_text: str, extra_js: str = '') -> subprocess.CompletedProcess[str]:
    blocks = extract_js_blocks(source_text)
    impl_block, example_block = blocks[0], blocks[1]
    published = extract_published_comments(example_block)

    runner = f"""import assert from 'node:assert/strict';
import vm from 'node:vm';

{impl_block}

{example_block}

const published = {json.dumps(published)};
const actual = {{
  preOrder,
  rootValue,
  rootHasChildren,
  node12IsLeaf,
  node121IsLeaf,
  node121Parent,
  removedExisting,
  postOrder,
  removedMissing,
  foundMissing,
  singleIsLeaf,
  singleHasChildren,
}};

// Assert against published comments parsed from the article
for (const [key, expr] of Object.entries(published)) {{
  const expectedVal = expr === 'undefined'
    ? undefined
    : vm.runInThisContext('(' + expr + ')');
  assert.deepStrictEqual(actual[key], expectedVal, `Mismatch for ${{key}}`);
}}

// Assert expected worked and boundary contract values
assert.deepStrictEqual(preOrder, ['AB', 'AC', 'BC', 'BG']);
assert.equal(rootValue, 'AB');
assert.equal(rootHasChildren, true);
assert.equal(node12IsLeaf, false);
assert.equal(node121IsLeaf, true);
assert.equal(node121Parent, 'BC');
assert.equal(removedExisting, true);
assert.deepStrictEqual(postOrder, ['AC', 'AB']);
assert.equal(removedMissing, false);
assert.equal(foundMissing, undefined);
assert.equal(singleIsLeaf, true);
assert.equal(singleHasChildren, false);
{extra_js}
console.log(JSON.stringify({{
  actual: {{
    ...actual,
    foundMissing: actual.foundMissing === undefined ? 'undefined' : actual.foundMissing,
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

    # Verify that a deliberate wrong published result causes assertion failure
    wrong_source = source_text.replace("['AB', 'AC', 'BC', 'BG']", "['AB', 'AC', 'BC', 'WRONG']", 1)
    if wrong_source == source_text:
        raise SystemExit('Could not construct deliberate wrong-result probe')
    wrong_res = run_node(wrong_source)
    if wrong_res.returncode == 0:
        raise SystemExit('Deliberate wrong-result check unexpectedly passed!')

    node_ver = subprocess.run(['node', '--version'], check=True, text=True, capture_output=True).stdout.strip()
    npm_ver = subprocess.run(['npm', '--version'], check=True, text=True, capture_output=True).stdout.strip()

    evidence = {
        'task': 'R52-T031',
        'article': str(ARTICLE.relative_to(ROOT)),
        'inputs': {
            'tree_root': [1, 'AB'],
            'inserts': [[1, 11, 'AC'], [1, 12, 'BC'], [12, 121, 'BG']],
            'remove_existing': 12,
            'boundary_absent_key': 99,
            'boundary_single_node': [0, 'ROOT'],
        },
        'expected': {
            'preOrder': ['AB', 'AC', 'BC', 'BG'],
            'rootValue': 'AB',
            'rootHasChildren': True,
            'node12IsLeaf': False,
            'node121IsLeaf': True,
            'node121Parent': 'BC',
            'removedExisting': True,
            'postOrder': ['AC', 'AB'],
            'removedMissing': False,
            'foundMissing': 'undefined',
            'singleIsLeaf': True,
            'singleHasChildren': False,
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
    print('R52-T031 assertions passed (deliberate wrong-result exit code:', wrong_res.returncode, ')')


if __name__ == '__main__':
    main()
