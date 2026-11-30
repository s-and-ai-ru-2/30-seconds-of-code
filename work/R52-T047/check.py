#!/usr/bin/env python3
"""
R52-T047 check script:
Extract the published construct-url JavaScript example and expected output
from content/snippets/js/s/construct-url.md, execute it with Node.js,
and verify that output matches the article's text fence.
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
ARTICLE = ROOT / "content" / "snippets" / "js" / "s" / "construct-url.md"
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

    # Target the block containing the template literal and boundaryQuery
    target_js = next(
        (block for block in js_fences if "boundaryQuery" in block and "Where's Waldø?" in block),
        None,
    )
    require(target_js is not None, "Target JavaScript block with boundaryQuery not found")

    expected_output = text_fences[0].strip().splitlines()
    require(len(expected_output) == 2, f"Expected 2 output lines, got {len(expected_output)}")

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

        # Step-by-step intermediate state derivation validation
        base = "https://examp.le?q="
        query = "Where's Waldø?"
        step1 = base + query
        require(step1 == "https://examp.le?q=Where's Waldø?", "Step 1 derivation mismatch")

        locale_part = "&lang=en-US"
        step2 = step1 + locale_part
        require(step2 == "https://examp.le?q=Where's Waldø?&lang=en-US", "Step 2 derivation mismatch")

        campaign_part = "&from=promo_email"
        step3 = step2 + campaign_part
        require(
            step3 == "https://examp.le?q=Where's Waldø?&lang=en-US&from=promo_email",
            "Step 3 derivation mismatch",
        )

        boundary_query = "a&b=c"
        boundary_step = base + boundary_query + locale_part + campaign_part
        require(
            boundary_step == "https://examp.le?q=a&b=c&lang=en-US&from=promo_email",
            "Boundary step mismatch",
        )

        # Deliberate wrong result check: must reject incorrect expectations
        wrong_result_rejected = False
        try:
            require(actual_output == ["wrong:url1", "wrong:url2"], "probe wrong result")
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
            "task": "R52-T047",
            "article": str(ARTICLE.relative_to(ROOT)),
            "tool_versions": {
                "python": platform.python_version(),
                "node": node_version,
                "npm": npm_version,
            },
            "expected_output": expected_output,
            "actual_output": actual_output,
            "step_by_step_derivation": [
                {"step": 1, "description": "Base with query", "state": step1},
                {"step": 2, "description": "Append locale", "state": step2},
                {"step": 3, "description": "Append campaign", "state": step3},
                {"step": "boundary", "description": "Unencoded delimiter parameter injection", "state": boundary_step},
            ],
            "deliberate_wrong_result_rejected": wrong_result_rejected,
            "status": "PASS",
        }

        (WORK / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
        print("PASS: R52-T047 verification succeeded!")
        print(f"Tool versions: Python {platform.python_version()}, Node {node_version}, npm {npm_version}")
        print(f"Actual output: {actual_output}")
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)


if __name__ == "__main__":
    main()
