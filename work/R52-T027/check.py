#!/usr/bin/env python3
"""
R52-T027 check script: extract the runnable exact-string-match example from
content/snippets/js/s/common-regexp-cheatsheet.md and assert its output.
Exits non-zero on any assertion failure or subprocess error.
"""
import re
import subprocess
import sys
import os
import tempfile

REPO_ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..'))
ARTICLE = os.path.join(
    REPO_ROOT, 'content', 'snippets', 'js', 's', 'common-regexp-cheatsheet.md'
)
EXPECTED = ["true", "false", "false"]

def main():
    with open(ARTICLE, 'r') as f:
        source = f.read()

    # Find the block containing regexp.test calls
    blocks = re.findall(r'```js\n(.*?)```', source, re.DOTALL)
    target = next((b for b in blocks if 'regexp.test' in b and 'abc' in b), None)

    if target is None:
        print("ERROR: could not find the regexp.test example block", file=sys.stderr)
        sys.exit(1)

    with tempfile.NamedTemporaryFile(suffix='.mjs', mode='w', delete=False) as tmp:
        tmp.write(target)
        tmp_path = tmp.name

    try:
        result = subprocess.run(['node', tmp_path], capture_output=True, text=True)
        if result.returncode != 0:
            print(f"ERROR: node exited {result.returncode}", file=sys.stderr)
            print(result.stderr, file=sys.stderr)
            sys.exit(1)

        actual = result.stdout.splitlines()
        if actual != EXPECTED:
            print(f"FAIL: expected {EXPECTED!r}, got {actual!r}", file=sys.stderr)
            sys.exit(1)

        print("PASS: output matches expected")
    finally:
        os.unlink(tmp_path)

if __name__ == '__main__':
    main()
