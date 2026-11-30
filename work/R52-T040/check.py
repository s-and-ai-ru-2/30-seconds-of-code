from pathlib import Path
import re
import shutil
import subprocess


ROOT = Path(__file__).resolve().parents[2]
ARTICLE = ROOT / "content/snippets/js/s/unwind-object.md"
MARKER = "const example = unwind('b', { a: true, b: [1, 2] });"
EXPECTED = '[{"a":true,"b":1},{"a":true,"b":2}]\n[]\n'

text = ARTICLE.read_text(encoding="utf-8")
blocks = re.findall(r"```js\n(.*?)\n```", text, re.DOTALL)
example = next((block for block in blocks if MARKER in block), None)
if example is None:
    raise SystemExit("Could not find the published unwind example")

node = shutil.which("node") or "/Users/piyushkumarmahala/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node"
result = subprocess.run([node, "-e", example], text=True, capture_output=True, check=True)
if result.stdout != EXPECTED:
    raise AssertionError(f"Expected {EXPECTED!r}, got {result.stdout!r}")

mutant = example.replace("[key]: val", "[key]: rest[key]", 1)
if mutant == example:
    raise SystemExit("The one-operation mutation did not apply")
mutant_result = subprocess.run([node, "-e", mutant], text=True, capture_output=True, check=True)
if mutant_result.stdout == EXPECTED:
    raise AssertionError("The regression check did not distinguish the mutant")

print("Inputs: b=[1, 2] and the empty boundary b=[]")
print(f"Expected: {EXPECTED!r}")
print(f"Actual:   {result.stdout!r}")
print(f"Mutant actual: {mutant_result.stdout!r}")
print("Mutation check: detected changed property value")
print(f"Node: {subprocess.run([node, '--version'], text=True, capture_output=True, check=True).stdout.strip()}")
