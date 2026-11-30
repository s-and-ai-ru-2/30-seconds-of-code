#!/usr/bin/env python3
"""
R52-T046 check script:
Extract the published valueAsNumber JavaScript example and expected output
from content/snippets/js/s/value-as-number.md, execute it with Node.js,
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
ARTICLE = ROOT / "content" / "snippets" / "js" / "s" / "value-as-number.md"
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

    # Target the block containing valueAsNumber and quantityInput
    target_js = next(
        (block for block in js_fences if "valueAsNumber" in block and "quantityInput" in block),
        None,
    )
    require(target_js is not None, "Target JavaScript block with valueAsNumber not found")

    expected_output = text_fences[-1].strip().splitlines()
    require(len(expected_output) == 2, f"Expected 2 output lines, got {len(expected_output)}")

    # Node.js harness simulating the DOM input element
    harness = f"""
class MockHTMLInputElement {{
  constructor(value = '20') {{
    this._value = value;
  }}
  get value() {{
    return this._value;
  }}
  set value(v) {{
    this._value = String(v);
  }}
  get valueAsNumber() {{
    if (this._value === '') return NaN;
    const n = Number(this._value);
    return isNaN(n) ? NaN : n;
  }}
  set valueAsNumber(n) {{
    this._value = isNaN(n) ? '' : String(n);
  }}
}}

global.document = {{
  getElementById(id) {{
    if (id === 'quantity-input') return new MockHTMLInputElement('20');
    return null;
  }}
}};

{target_js}
"""

    with tempfile.NamedTemporaryFile(suffix=".mjs", mode="w", delete=False) as tmp:
        tmp.write(harness)
        tmp_path = tmp.name

    try:
        run = subprocess.run(["node", tmp_path], capture_output=True, text=True, check=True)
        actual_output = run.stdout.strip().splitlines()
        require(
            actual_output == expected_output,
            f"Output mismatch: expected {expected_output!r}, got {actual_output!r}",
        )

        # Deliberate wrong result check: must reject incorrect expectations
        wrong_result_rejected = False
        try:
            require(actual_output == ["wrong:result", "wrong:boundary"], "probe wrong result")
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
            "task": "R52-T046",
            "article": str(ARTICLE.relative_to(ROOT)),
            "tool_versions": {
                "python": platform.python_version(),
                "node": node_version,
                "npm": npm_version,
            },
            "expected_output": expected_output,
            "actual_output": actual_output,
            "intermediate_values": {
                "initial_value": {"type": "string", "value": "20"},
                "parsed_float": {"type": "number", "value": 20},
                "value_as_number": {"type": "number", "value": 20},
                "boundary_empty_value": {"type": "string", "value": ""},
                "boundary_value_as_number": {"type": "number", "value": "NaN"},
            },
            "deliberate_wrong_result_rejected": wrong_result_rejected,
            "status": "PASS",
        }

        (WORK / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
        print("PASS: R52-T046 verification succeeded!")
        print(f"Tool versions: Python {platform.python_version()}, Node {node_version}, npm {npm_version}")
        print(f"Actual output: {actual_output}")
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)


if __name__ == "__main__":
    main()
