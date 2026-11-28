#!/usr/bin/env python3
"""
R52-T028 check script: extract both runnable examples from
content/snippets/js/s/cannot-extend-proxy-object.md and assert their output.
Exits non-zero on any assertion failure or subprocess error.
"""
import re
import subprocess
import sys
import os
import tempfile

REPO_ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..'))
ARTICLE = os.path.join(
    REPO_ROOT, 'content', 'snippets', 'js', 's', 'cannot-extend-proxy-object.md'
)

def run_block(label, code, expected_lines):
    with tempfile.NamedTemporaryFile(suffix='.mjs', mode='w', delete=False) as tmp:
        tmp.write(code)
        tmp_path = tmp.name
    try:
        result = subprocess.run(['node', tmp_path], capture_output=True, text=True)
        if result.returncode != 0:
            print(f"ERROR [{label}]: node exited {result.returncode}", file=sys.stderr)
            print(result.stderr, file=sys.stderr)
            sys.exit(1)
        actual_lines = result.stdout.splitlines()
        if actual_lines != expected_lines:
            print(f"FAIL [{label}]: expected {expected_lines!r}, got {actual_lines!r}", file=sys.stderr)
            sys.exit(1)
        print(f"PASS [{label}]")
    finally:
        os.unlink(tmp_path)

def main():
    with open(ARTICLE, 'r') as f:
        source = f.read()

    blocks = re.findall(r'```js\n(.*?)```', source, re.DOTALL)
    if len(blocks) < 2:
        print(f"ERROR: expected at least 2 js blocks, found {len(blocks)}", file=sys.stderr)
        sys.exit(1)

    # Block 1: MyProxy worked example + boundary (set trap log + read existing key)
    block1 = next((b for b in blocks if 'MyProxy' in b and 'myProxy.b = 2' in b), None)
    if block1 is None:
        print("ERROR: could not find MyProxy example block", file=sys.stderr)
        sys.exit(1)
    run_block(
        "MyProxy example",
        block1,
        ["Called with b = 2", "1"]
    )

    # Block 2: failure case — class extends Proxy throws TypeError
    block2 = next((b for b in blocks if 'extends Proxy' in b), None)
    if block2 is None:
        print("ERROR: could not find 'extends Proxy' failure block", file=sys.stderr)
        sys.exit(1)
    run_block(
        "extends Proxy failure",
        block2,
        ["true", "Class extends value does not have valid prototype property undefined"]
    )

    print("ALL CHECKS PASSED")

if __name__ == '__main__':
    main()
