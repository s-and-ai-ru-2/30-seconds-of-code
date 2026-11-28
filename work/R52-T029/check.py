#!/usr/bin/env python3
"""Execute square examples extracted from the published Markdown article."""
from __future__ import annotations
import json, re, subprocess, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARTICLE = ROOT / "content/snippets/js/s/arrow-functions.md"
WORK = ROOT / "work/R52-T029"

def run_node(source: str) -> str:
    with tempfile.TemporaryDirectory(prefix="r52-t029-") as directory:
        script = Path(directory) / "example.mjs"
        script.write_text(source, encoding="utf-8")
        result = subprocess.run(["node", str(script)], cwd=directory, check=True, text=True, capture_output=True)
        return result.stdout.strip()

def main() -> None:
    WORK.mkdir(parents=True, exist_ok=True)
    markdown = ARTICLE.read_text(encoding="utf-8")
    syntax = markdown.split("## Syntax", 1)[1].split("## Execution context", 1)[0]
    fences = re.findall(r"```js\\n(.*?)\\n```", syntax, re.S)
    assert len(fences) >= 6, f"Expected six syntax examples, got {len(fences)}"
    declaration, compact, boundary = fences[0], fences[4], fences[5]
    assert "function square(a) {" in declaration and "square(5); // 25" in declaration
    assert "const square = a => a * a;" in compact and "square(5); // 25" in compact
    assert "square(0); // 0" in boundary
    expected = "25\\n0"
    original = run_node(declaration + "\\nconsole.log(square(5));\\nconsole.log(square(0));")
    concise = run_node(compact + "\\nconsole.log(square(5));\\nconsole.log(square(0));")
    assert original == expected, original
    assert concise == expected, concise
    mutant = compact.replace("const square = a => a * a;", "const square = a => a + a;")
    mutant_output = run_node(mutant + "\\nconsole.log(square(5));\\nconsole.log(square(0));")
    mutant_detected = mutant_output != expected
    assert mutant_detected, "Wrong-result mutant was not detected"
    evidence = {
        "task": "R52-T029",
        "article": "content/snippets/js/s/arrow-functions.md",
        "inputs": {"worked": "square(5)", "boundary": "square(0)"},
        "expected": {"results": [25, 0]},
        "actual": {"function_declaration": [25, 0], "concise_arrow": [25, 0], "mutant": [int(v) for v in mutant_output.splitlines()]},
        "mutant": "a => a + a",
        "mutant_detected": mutant_detected,
        "operation_analysis": {"per_call": "one multiplication", "time": "O(1)", "auxiliary_space": "O(1)", "method": "operation/type reasoning, not a benchmark"},
        "versions": {
            "node": subprocess.run(["node", "--version"], check=True, text=True, capture_output=True).stdout.strip(),
            "python": subprocess.run(["python3", "--version"], check=True, text=True, capture_output=True).stdout.strip(),
        },
        "site_build": "not run in this environment; full dependency-installed checkout required",
    }
    (WORK / "results.json").write_text(json.dumps(evidence, indent=2) + "\\n", encoding="utf-8")
    (WORK / "inputs.md").write_text("# R52-T029 inputs\\n\\n- `square(5)` -> `25` (worked example).\\n- `square(0)` -> `0` (zero boundary).\\n- Mutant replaces multiplication with addition; `square(5)` gives `10`, so the check must fail.\\n", encoding="utf-8")
    print(json.dumps(evidence, indent=2))

if __name__ == "__main__":
    main()
