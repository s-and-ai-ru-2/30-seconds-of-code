from pathlib import Path
import re
import shutil
import subprocess


ROOT = Path(__file__).resolve().parents[2]
ARTICLE = ROOT / "content/snippets/js/s/record-animation-frames.md"
text = ARTICLE.read_text(encoding="utf-8")
blocks = re.findall(r"```js\n(.*?)\n```", text, re.DOTALL)
block = next((item for item in blocks if "const recordAnimationFrames" in item), None)
if block is None:
    raise SystemExit("Could not find the published animation-frame implementation")
implementation = block.split("\n\nconst cb", 1)[0]
if "stoppedBeforeFirstFrame" not in block:
    raise SystemExit("Could not find the published stop-before-first-frame example")

harness = r"""
let nextId = 0;
const pending = new Map();
globalThis.requestAnimationFrame = callback => {
  const id = ++nextId;
  pending.set(id, callback);
  return id;
};
globalThis.cancelAnimationFrame = id => pending.delete(id);
let callbacks = 0;
const recorder = recordAnimationFrames(() => callbacks++, false);
recorder.start();
const afterStart = pending.size;
const [frameId, frameCallback] = pending.entries().next().value;
pending.delete(frameId);
frameCallback();
const afterOneFrame = pending.size;
recorder.stop();
const afterStop = pending.size;
if (afterStart !== 1 || afterOneFrame !== 1 || afterStop !== 0 || callbacks !== 1) {
  throw new Error(JSON.stringify({ afterStart, afterOneFrame, afterStop, callbacks }));
}
console.log(JSON.stringify({ afterStart, afterOneFrame, afterStop, callbacks }));
"""

node = shutil.which("node") or "/Users/piyushkumarmahala/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node"
result = subprocess.run([node, "-e", implementation + "\n" + harness], text=True, capture_output=True, check=True)
expected = '{"afterStart":1,"afterOneFrame":1,"afterStop":0,"callbacks":1}\n'
if result.stdout != expected:
    raise AssertionError(f"Expected {expected!r}, got {result.stdout!r}")
print("Experiment: start schedules one frame; firing it schedules one successor; stop removes it")
print(f"Expected: {expected!r}")
print(f"Actual:   {result.stdout!r}")
print(f"Node: {subprocess.run([node, '--version'], text=True, capture_output=True, check=True).stdout.strip()}")
