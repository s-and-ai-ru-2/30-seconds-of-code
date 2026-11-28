#!/usr/bin/env python3
"""
R52-T029 check script: extract the runnable square example from
content/snippets/js/s/arrow-functions.md and assert its output.
"""
import re
import subprocess
import sys
import tempfile
import os

REPO_ROOT = os.path.join(os.path.dirname(__file__), '..', '..')
ARTICLE = os.path.normpath(
    os.path.join(REPO_ROOT, 'content/snippets/js/s/arrow-functions.md')
)
EXPECTED = "16\n0\n"

def main():
    with open(ARTICLE, 'r') as f:
        source = f.read()

    # Find all fenced js code blocks
    blocks = re.findall(r'```js\n(.*?)```', source, re.DOTALL)
    if not blocks:
        print("ERROR: no js code blocks found in article", file=sys.stderr)
        sys.exit(1)

    # The runnable example is the one that contains square(4) and square(0)
    target = None
    for block in blocks:
        if 'square(4)' in block and 'square(0)' in block:
            target = block
            break

    if target is None:
        print("ERROR: could not find the square(4)/square(0) example block", file=sys.stderr)
        sys.exit(1)

    with tempfile.NamedTemporaryFile(suffix='.mjs', mode='w', delete=False) as tmp:
        tmp.write(target)
        tmp_path = tmp.name

    try:
        result = subprocess.run(
            ['node', tmp_path],
            capture_output=True, text=True
        )
        if result.returncode != 0:
            print(f"ERROR: node exited {result.returncode}", file=sys.stderr)
            print(result.stderr, file=sys.stderr)
            sys.exit(1)

        actual = result.stdout
        if actual != EXPECTED:
            print(f"FAIL: expected {repr(EXPECTED)}, got {repr(actual)}", file=sys.stderr)
            sys.exit(1)

        print("PASS: output matches expected")
    finally:
        os.unlink(tmp_path)

if __name__ == '__main__':
    main()
