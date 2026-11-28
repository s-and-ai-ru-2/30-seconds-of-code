#!/usr/bin/env python3
"""Run examples extracted from the Proxy article."""
from __future__ import annotations
import json, re, subprocess, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
ARTICLE = ROOT / "content/snippets/js/s/cannot-extend-proxy-object.md"
WORK = ROOT / "work/R52-T028"
def run_node(source: str) -> str:
    with tempfile.TemporaryDirectory(prefix="r52-t028-") as d:
        p = Path(d) / "example.mjs"
        p.write_text(source, encoding="utf-8")
        r = subprocess.run(["node", str(p)], cwd=d, check=True, text=True, capture_output=True)
        return r.stdout.strip()
def ver(args: list[str]) -> str:
    return subprocess.run(args, check=True, text=True, capture_output=True).stdout.strip()
def main() -> None:
    WORK.mkdir(parents=True, exist_ok=True)
    md = ARTICLE.read_text(encoding="utf-8")
    fence = chr(96) * 3
    snippets = re.findall(re.escape(fence) + r"js\n(.*?)\n" + re.escape(fence), md, re.S)
    assert len(snippets) == 1, f"Expected one JS fence, found {len(snippets)}"
    code = snippets[0]
    assert "return new Proxy(this, {" in code
    assert "set(object, key, value) {" in code
    assert "myProxy.b = 2;" in code
    assert "console.log(myProxy.a); // 1" in code
    assert "console.log(myProxy.b); // 2" in code
    actual = run_node(code + "\nconsole.log(JSON.stringify([myProxy.a, myProxy.b]));")
    expected = ["Called with b = 2", "1", "2", "[1,2]"]
    assert actual.splitlines() == expected, actual
    setup = code.split("const myProxy = new MyProxy({ a: 1 });", 1)[0]
    boundary = run_node(setup + "const emptyProxy = new MyProxy({});\nemptyProxy.x = 0;\nconsole.log(emptyProxy.x);")
    assert boundary.splitlines() == ["Called with x = 0", "0"], boundary
    bad = run_node("try { eval('class Child extends Proxy {}'); } catch (e) { console.log(e.name); }")
    assert bad == "TypeError", bad
    evidence = {
      "task": "R52-T028",
      "worked_input": "new MyProxy({ a: 1 }); myProxy.b = 2",
      "expected": {"log": "Called with b = 2", "values": [1, 2]},
      "actual": actual.splitlines(),
      "boundary_input": "new MyProxy({}); emptyProxy.x = 0",
      "boundary_expected": ["Called with x = 0", "0"],
      "boundary_actual": boundary.splitlines(),
      "unsupported_case": "class Child extends Proxy {}",
      "unsupported_expected": "TypeError", "unsupported_actual": bad,
      "versions": {"node": ver(["node", "--version"]), "python": ver(["python3", "--version"]), "npm": ver(["npm", "--version"])},
      "site_build": "not run; full checkout and installed dependencies unavailable",
      "rendered_page": "not inspected; full checkout and build dependencies unavailable"
    }
    (WORK / "results.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    (WORK / "inputs.md").write_text("# R52-T028 inputs\n\n- Worked: MyProxy({a:1}); myProxy.b=2 -> trap log and values [1,2].\n- Empty input: MyProxy({}); emptyProxy.x=0 -> trap log and value 0.\n- Unsupported misconception: class Child extends Proxy {} -> TypeError.\n", encoding="utf-8")
    print(json.dumps(evidence, indent=2))
if __name__ == "__main__":
    main()
