from pathlib import Path
import re
import shutil
import subprocess


ROOT = Path(__file__).resolve().parents[2]
ARTICLE = ROOT / "content/snippets/js/s/array-filtering-tips.md"
MARKER = "const noMatch = arr.find(x => x > 5);"
EXPECTED = "4\nundefined\n"

text = ARTICLE.read_text(encoding="utf-8")
blocks = re.findall(r"```js\n(.*?)\n```", text, re.DOTALL)
example = next((block for block in blocks if MARKER in block), None)
if example is None:
    raise SystemExit("Could not find the published Array.prototype.find example")

node = shutil.which("node") or "/Users/piyushkumarmahala/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node"
result = subprocess.run([node, "-e", example], text=True, capture_output=True, check=True)
if result.stdout != EXPECTED:
    raise AssertionError(f"Expected {EXPECTED!r}, got {result.stdout!r}")
print("Inputs: [1, 2, 3, 4, 5], predicates x > 3 and x > 5")
print(f"Expected: {EXPECTED!r}")
print(f"Actual:   {result.stdout!r}")
print(f"Node: {subprocess.run([node, '--version'], text=True, capture_output=True, check=True).stdout.strip()}")
