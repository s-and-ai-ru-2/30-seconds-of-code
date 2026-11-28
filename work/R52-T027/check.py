#!/usr/bin/env python3
"""Execute exact-string regexp examples extracted from the article Markdown."""
from __future__ import annotations

import json
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARTICLE = ROOT / "content/snippets/js/s/common-regexp-cheatsheet.md"
WORK = ROOT / "work/R52-T027"


def run_node(source: str) -> str:
    with tempfile.TemporaryDirectory(prefix="r52-t027-") as directory:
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


def version(command: list[str]) -> str:
    return subprocess.run(
        command, check=True, text=True, capture_output=True
    ).stdout.strip()


def main() -> None:
    WORK.mkdir(parents=True, exist_ok=True)
    markdown = ARTICLE.read_text(encoding="utf-8")
    section = markdown.split("## Exact string match", 1)[1].split(
        "## Match empty string", 1
    )[0]
    fence = chr(96) * 3
    pattern = re.escape(fence) + r"js\n(.*?)\n" + re.escape(fence)
    examples = re.findall(pattern, section, re.S)
    assert len(examples) == 2, f"Expected two JS examples, found {len(examples)}"

    worked, boundary = examples
    for fragment in [
        "const regexp = /^abc$/;",
        "regexp.test('abc')",
        "const inputs = ['abc', 'ab', 'xabc', 'abcd'];",
        "inputs.map(input => regexp.test(input))",
        "[true,false,false,false]",
    ]:
        assert fragment in worked, f"Missing published example fragment: {fragment}"
    assert "regexp.test('')" in boundary

    worked_actual = run_node(worked)
    worked_expected = "true\n[true,false,false,false]"
    assert worked_actual == worked_expected, worked_actual

    boundary_actual = run_node(boundary)
    boundary_expected = "false"
    assert boundary_actual == boundary_expected, boundary_actual

    # Remove both anchors as a temporary mutant; the extra and prefixed
    # strings now match, so the fixture output must differ.
    mutant = worked.replace(
        "const regexp = /^abc$/;",
        "const regexp = /abc/;",
        1,
    )
    assert mutant != worked, "The deliberate regexp mutant was not applied"
    mutant_actual = run_node(mutant)
    mutant_detected = mutant_actual != worked_actual
    assert mutant_detected, "The checker did not detect the missing-anchor mutant"

    evidence = {
        "task": "R52-T027",
        "article": "content/snippets/js/s/common-regexp-cheatsheet.md",
        "worked_inputs": ["abc", "ab", "xabc", "abcd"],
        "worked_expected": [True, False, False, False],
        "worked_actual": worked_actual,
        "boundary_input": "empty string",
        "boundary_expected": False,
        "boundary_actual": boundary_actual,
        "mutant": "/^abc$/ -> /abc/",
        "mutant_actual": mutant_actual,
        "mutant_detected": mutant_detected,
        "derivation": {
            "map": "visits inputs in order and returns a new result array",
            "abc": "starts at index 0, all three literals consumed, ends at input end -> true",
            "ab": "missing required c -> false",
            "xabc": "match begins after index 0; start anchor rejects -> false",
            "abcd": "extra d after abc; end anchor rejects -> false",
            "result": "[true, false, false, false]",
        },
        "versions": {
            "node": version(["node", "--version"]),
            "python": version(["python3", "--version"]),
            "npm": version(["npm", "--version"]),
        },
        "site_build": "not run here; full repository checkout and dependencies unavailable",
        "rendered_page": "not inspected here; full checkout and build dependencies unavailable",
    }
    (WORK / "results.json").write_text(
        json.dumps(evidence, indent=2) + "\n", encoding="utf-8"
    )
    (WORK / "inputs.md").write_text(
        "# R52-T027 test inputs\n\n"
        "- Worked fixture: ['abc', 'ab', 'xabc', 'abcd'] with /^abc$/; "
        "expected booleans [true, false, false, false].\n"
        "- Literal worked input: 'abc'; expected regexp.test('abc') to be true.\n"
        "- Boundary input: empty string; expected false.\n"
        "- Deliberate mutant removes both anchors; prefixed and suffixed fixture "
        "strings then match, so the output differs.\n",
        encoding="utf-8",
    )
    print(json.dumps(evidence, indent=2))


if __name__ == "__main__":
    main()
