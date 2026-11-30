#!/usr/bin/env python3
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARTICLE = ROOT / "content/snippets/js/s/singleton-proxy.md"
EVIDENCE = Path(__file__).resolve().parent
EXPECTED = "first\nfirst\ntrue\nundefined\n"

markdown = ARTICLE.read_text(encoding="utf-8")
fence = chr(96) * 3
blocks = re.findall(fence + r"js\s*\n(.*?)\n" + fence, markdown, re.DOTALL)
if not blocks:
    raise AssertionError("No executable JavaScript examples found in the article")
source = "\n\n".join(blocks) + "\n"

def execute(example, name):
    input_file = EVIDENCE / name
    input_file.write_text(example, encoding="utf-8")
    return subprocess.run(["node", str(input_file)], cwd=ROOT, text=True, capture_output=True, check=True)

actual = execute(source, "actual_example.mjs")
if actual.stdout != EXPECTED:
    raise AssertionError(f"Expected {EXPECTED!r}, got {actual.stdout!r}")
wrong_source = source.replace("myObj2.printMsg();", "console.log('deliberately wrong');", 1)
wrong = execute(wrong_source, "wrong_result_example.mjs")
if wrong.stdout == EXPECTED:
    raise AssertionError("The check accepted a deliberate wrong result")

versions = {
    "python": sys.version.split()[0],
    "node": subprocess.run(["node", "--version"], text=True, capture_output=True, check=True).stdout.strip(),
}
npm = shutil.which("npm")
if npm:
    versions["npm"] = subprocess.run([npm, "--version"], text=True, capture_output=True, check=True).stdout.strip()
(EVIDENCE / "results.json").write_text(json.dumps({
    "article": str(ARTICLE.relative_to(ROOT)),
    "input": "actual_example.mjs extracted from every JavaScript fence in the article",
    "expected_stdout": EXPECTED,
    "actual_stdout": actual.stdout,
    "bounded_variations": ["changed argument", "no arguments", "null", "separate proxy for same class", "different class", "first constructor state"],
    "deliberate_wrong_result_rejected": True,
    "versions": versions,
}, indent=2) + "\n", encoding="utf-8")
print("Published examples passed; deliberate wrong result rejected.")
print(f"Node {versions['node']} | Python {versions['python']}")
