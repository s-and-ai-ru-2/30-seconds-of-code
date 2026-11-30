#!/usr/bin/env python3
"""
R52-T050 check script:
Extract the published all JavaScript example and expected output
from content/snippets/js/s/check-array-values-are-truthy.md, execute it with Node.js,
and verify that output matches the article's text fence.
Also verifies mutant killing against the one-operation mutant (every -> some).
Exits non-zero on any assertion failure or subprocess error.
"""
from __future__ import annotations

import json
import os
import platform
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARTICLE = ROOT / "content" / "snippets" / "js" / "s" / "check-array-values-are-truthy.md"
WORK = Path(__file__).resolve().parent


def require(condition: bool, message: str) -> None:
    if not condition:
        print(f"FAIL: {message}", file=sys.stderr)
        raise AssertionError(message)


def main() -> None:
    source = ARTICLE.read_text(encoding="utf-8")

    js_fences = re.findall(r"```js\s*\n(.*?)\n```", source, re.DOTALL)
    text_fences = re.findall(r"```text\s*\n(.*?)\n```", source, re.DOTALL)

    require(bool(js_fences), "No JavaScript code fence found in article")
    require(bool(text_fences), "No expected output text fence found in article")

    target_js = next(
        (block for block in js_fences if "const all = " in block and "all([1, 0, 3])" in block),
        None,
    )
    require(target_js is not None, "Target JavaScript block with all not found")

    expected_output = text_fences[0].strip().splitlines()
    require(len(expected_output) == 4, f"Expected 4 output lines, got {len(expected_output)}")

    with tempfile.NamedTemporaryFile(suffix=".mjs", mode="w", delete=False) as tmp:
        tmp.write(target_js)
        tmp_path = tmp.name

    try:
        run = subprocess.run(["node", tmp_path], capture_output=True, text=True, check=True)
        actual_output = run.stdout.strip().splitlines()
        require(
            actual_output == expected_output,
            f"Output mismatch: expected {expected_output!r}, got {actual_output!r}",
        )

        # Mutation testing verification: one-operation mutant (every -> some)
        mutant_code = target_js.replace("arr.every(fn)", "arr.some(fn)")
        mutant_run = subprocess.run(
            ["node", "-e", mutant_code], capture_output=True, text=True, check=True
        )
        mutant_output = mutant_run.stdout.strip().splitlines()
        # The mutant returns 'true' for all([1, 0, 3]), whereas correct implementation returns 'false'
        require(
            mutant_output != expected_output,
            "Mutation test failed: mutant was not distinguished from correct implementation",
        )
        mutant_killed = mutant_output[-1] == "true" and expected_output[-1] == "false"
        require(mutant_killed, "Mutant (arr.some) was not killed by the mixed truthy test")

        # Deliberate wrong result check: must reject incorrect expectations
        wrong_result_rejected = False
        try:
            require(actual_output == ["false", "false", "false", "true"], "probe wrong result")
        except AssertionError:
            wrong_result_rejected = True

        require(wrong_result_rejected, "Checker failed to reject a deliberate wrong result")

        node_version = subprocess.run(
            ["node", "--version"], capture_output=True, text=True, check=True
        ).stdout.strip()
        npm_version = subprocess.run(
            ["npm", "--version"], capture_output=True, text=True, check=True
        ).stdout.strip()

        # Save results and environment metadata
        WORK.mkdir(parents=True, exist_ok=True)
        results = {
            "task": "R52-T050",
            "article": str(ARTICLE.relative_to(ROOT)),
            "tool_versions": {
                "python": platform.python_version(),
                "node": node_version,
                "npm": npm_version,
            },
            "expected_output": expected_output,
            "actual_output": actual_output,
            "mutation_testing": {
                "mutant_operation": "arr.every -> arr.some",
                "mutant_output": mutant_output,
                "distinguishing_test": "all([1, 0, 3])",
                "correct_result": False,
                "mutant_result": True,
                "mutant_killed": mutant_killed,
            },
            "deliberate_wrong_result_rejected": wrong_result_rejected,
            "status": "PASS",
        }

        (WORK / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
        print("PASS: R52-T050 verification succeeded!")
        print(f"Tool versions: Python {platform.python_version()}, Node {node_version}, npm {npm_version}")
        print(f"Actual output: {actual_output}")
        print("Mutant killed: arr.every -> arr.some successfully distinguished")
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)


if __name__ == "__main__":
    main()
