#!/usr/bin/env python3
"""
R52-T030 checker: extracts the asynchronous example from the article markdown,
executes it with Node.js, and asserts the expected output.

Exits non-zero on any assertion failure or subprocess error.
"""
import re
import subprocess
import sys
import os
import shutil
import tempfile

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ARTICLE = os.path.join(
    REPO_ROOT,
    "content", "snippets", "js", "s", "create-directory-if-not-exists.md",
)

# ── 1. Extract the first JS code block from the article (the async example) ──

with open(ARTICLE, encoding="utf-8") as f:
    source = f.read()

blocks = re.findall(r"```js\n(.*?)```", source, re.DOTALL)
if not blocks:
    print("FAIL: no ```js``` block found in article", file=sys.stderr)
    sys.exit(1)

async_block = blocks[0]  # first block = asynchronous approach example

# Verify the extracted block contains the function we care about
if "createDirIfNotExists" not in async_block:
    print("FAIL: extracted block does not contain createDirIfNotExists", file=sys.stderr)
    sys.exit(1)

# ── 2. Build a runnable .mjs script from the extracted block ─────────────────
#
# The article example uses ES module `import` and top-level `await`.
# Node.js v14+ supports top-level await in .mjs files, so we emit it as-is.

runner = async_block.rstrip() + "\n"

# ── 3. Run in a temporary directory so we don't pollute the repo ──────────────

tmpdir = tempfile.mkdtemp(prefix="r52-t030-")
try:
    script_path = os.path.join(tmpdir, "example.mjs")
    with open(script_path, "w", encoding="utf-8") as f:
        f.write(runner)

    result = subprocess.run(
        ["node", script_path],
        capture_output=True,
        text=True,
        cwd=tmpdir,
    )

    stdout = result.stdout.strip()
    stderr = result.stderr.strip()

    print("=== stdout ===")
    print(stdout)
    if stderr:
        print("=== stderr ===")
        print(stderr)

    if result.returncode != 0:
        print(f"FAIL: Node.js exited with code {result.returncode}", file=sys.stderr)
        sys.exit(1)

    # ── 4. Assert expected output ─────────────────────────────────────────────
    #
    # The example logs:
    #   true   <- directory was created on first call
    #   true   <- directory still exists after second call (boundary: no error)

    expected_lines = ["true", "true"]
    actual_lines = stdout.splitlines()

    if actual_lines != expected_lines:
        print(
            f"FAIL: expected output {expected_lines!r}, got {actual_lines!r}",
            file=sys.stderr,
        )
        sys.exit(1)

    print("PASS: output matches expected", flush=True)

finally:
    shutil.rmtree(tmpdir, ignore_errors=True)
