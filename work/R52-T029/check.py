#!/usr/bin/env python3
"""Execute square examples extracted from the published Markdown article."""
from __future__ import annotations

import json
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARTICLE = ROOT / "content/snippets/js/s/arrow-functions.md"
WORK = ROOT / "work/R52-T029"


def run_node(source: str) -> str:
    with tempfile.TemporaryDirectory(prefix="r52-t029-") as directory:
        script = Path(directory) / "example.mjs"
        script.write_text(source, encoding="utf-8")
        result = subprocess.run(
            ["node", str(script)],
            cwd=directory,
            check=True,
            text=True,
            capture_output=True,
        )
        return result.stdout.strip()


def main() -> None:
    WORK.mkdir(parents=True, exist_ok=True)
    markdown = ARTICLE.read_text(encoding="utf-8")
    syntax = markdown.split("## Syntax", 1)[1].split("## Execution context", 1)[0]
    fence = chr(96) * 3
    pattern = re.escape(fence) + r"js\n(.*?)\n" + re.escape(fence)
    examples = re.findall(pattern, syntax, re.S)
    assert len(examples) >= 6, f"Expected six syntax examples, got {len(examples)}"

    declaration, compact, boundary = examples[0], examples[4], examples[5]
    assert "function square(a) {" in declaration
    assert "square(5); // 25" in declaration
    assert "const square = a => a * a;" in compact
    assert "square(5); // 25" in compact
    assert "square(0); // 0" in boundary

    expected = "25\n0"
    original = run_node(
        declaration + "\nconsole.log(square(5));\nconsole.log(square(0));"
    )
    concise = run_node(
        compact + "\n" + boundary + "\nconsole.log(square(5));\nconsole.log(square(0));"
    )
    assert original == expected, original
    assert concise == expected, concise

    mutant = compact.replace(
        "const square = a => a * a;",
        "const square = a => a + a;",
    )
    mutant_output = run_node(
        mutant + "\n" + boundary + "\nconsole.log(square(5));\nconsole.log(square(0));"
    )
    mutant_detected = mutant_output != expected
    assert mutant_detected, "Wrong-result mutant was not detected"

    evidence = {
        "task": "R52-T029",
        "article": "content/snippets/js/s/arrow-functions.md",
        "inputs": {"worked": "square(5)", "boundary": "square(0)"},
        "expected": {"results": [25, 0]},
        "actual": {
            "function_declaration": [25, 0],
            "concise_arrow": [25, 0],
            "mutant": [int(value) for value in mutant_output.splitlines()],
        },
        "mutant": "a => a + a",
        "mutant_detected": mutant_detected,
        "operation_analysis": {
            "per_call": "one multiplication",
            "time": "O(1)",
            "auxiliary_space": "O(1)",
            "method": "operation/type reasoning, not a benchmark",
        },
        "versions": {
            "node": subprocess.run(
                ["node", "--version"], check=True, text=True, capture_output=True
            ).stdout.strip(),
            "python": subprocess.run(
                ["python3", "--version"], check=True, text=True, capture_output=True
            ).stdout.strip(),
        },
        "site_build": "not run here; a full dependency-installed checkout is needed",
    }
    (WORK / "results.json").write_text(
        json.dumps(evidence, indent=2) + "\n", encoding="utf-8"
    )
    (WORK / "inputs.md").write_text(
        "# R52-T029 test inputs\n\n"
        "- Worked input: square(5), expected result 25.\n"
        "- Boundary input: square(0), expected result 0.\n"
        "- Wrong-result mutant replaces multiplication with addition; square(5) "
        "returns 10 and must fail the expected-result check.\n",
        encoding="utf-8",
    )
    print(json.dumps(evidence, indent=2))


if __name__ == "__main__":
    main()
