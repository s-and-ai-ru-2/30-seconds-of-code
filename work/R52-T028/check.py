#!/usr/bin/env python3
"""Run examples extracted from the Proxy article and test a deliberate mutant."""
from __future__ import annotations

import json
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARTICLE = ROOT / "content/snippets/js/s/cannot-extend-proxy-object.md"
WORK = ROOT / "work/R52-T028"


def run_node(source: str) -> str:
    with tempfile.TemporaryDirectory(prefix="r52-t028-") as directory:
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
    fence = chr(96) * 3
    pattern = re.escape(fence) + r"js\n(.*?)\n" + re.escape(fence)
    examples = re.findall(pattern, markdown, re.S)
    assert len(examples) == 1, f"Expected one JS fence, found {len(examples)}"
    code = examples[0]

    for fragment in [
        "return new Proxy(this, {",
        "set(object, key, value) {",
        "object[key] = value;",
        "myProxy.b = 2;",
        "console.log(myProxy.a); // 1",
        "console.log(myProxy.b); // 2",
    ]:
        assert fragment in code, f"Missing published fragment: {fragment}"

    actual = run_node(
        code + "\nconsole.log(JSON.stringify([myProxy.a, myProxy.b]));"
    )
    expected = ["Called with b = 2", "1", "2", "[1,2]"]
    assert actual.splitlines() == expected, actual

    setup = code.split("const myProxy = new MyProxy({ a: 1 });", 1)[0]
    boundary_code = (
        setup
        + "const emptyProxy = new MyProxy({});\n"
        + "emptyProxy.x = 0;\n"
        + "console.log(emptyProxy.x);"
    )
    boundary_actual = run_node(boundary_code)
    boundary_expected = ["Called with x = 0", "0"]
    assert boundary_actual.splitlines() == boundary_expected, boundary_actual

    unsupported = run_node(
        "try {\n"
        "  eval('class Child extends Proxy {}');\n"
        "} catch (error) {\n"
        "  console.log(error.name);\n"
        "}"
    )
    assert unsupported == "TypeError", unsupported

    mutant = code.replace(
        "object[key] = value;",
        "object[key] = undefined;",
        1,
    )
    assert mutant != code, "Mutant source operation was not found"
    mutant_actual = run_node(
        mutant + "\nconsole.log(JSON.stringify([myProxy.a, myProxy.b]));"
    )
    mutant_detected = mutant_actual != actual
    assert mutant_detected, "The checker did not detect the wrong stored value"

    evidence = {
        "task": "R52-T028",
        "article": "content/snippets/js/s/cannot-extend-proxy-object.md",
        "worked_input": "new MyProxy({ a: 1 }); myProxy.b = 2",
        "worked_expected": expected,
        "worked_actual": actual.splitlines(),
        "boundary_input": "new MyProxy({}); emptyProxy.x = 0",
        "boundary_expected": boundary_expected,
        "boundary_actual": boundary_actual.splitlines(),
        "unsupported_case": "class Child extends Proxy {}",
        "unsupported_expected": "TypeError",
        "unsupported_actual": unsupported,
        "mutant": "object[key] = value -> object[key] = undefined",
        "mutant_actual": mutant_actual.splitlines(),
        "mutant_detected": mutant_detected,
        "versions": {
            "node": version(["node", "--version"]),
            "python": version(["python3", "--version"]),
            "npm": version(["npm", "--version"]),
        },
        "site_build": "not run here; full repository checkout and dependencies required",
        "rendered_page": "not inspected here; full checkout and build dependencies unavailable",
    }
    (WORK / "results.json").write_text(
        json.dumps(evidence, indent=2) + "\n", encoding="utf-8"
    )
    (WORK / "inputs.md").write_text(
        "# R52-T028 test inputs\n\n"
        "- Worked: new MyProxy({ a: 1 }), then myProxy.b = 2; expected the "
        "trap log and readable values a = 1, b = 2.\n"
        "- Empty-object boundary: new MyProxy({}), then emptyProxy.x = 0; "
        "expected the trap log and stored value 0.\n"
        "- Unsupported misconception: class Child extends Proxy {}; expected "
        "TypeError because the built-in Proxy constructor has no prototype property.\n"
        "- Deliberate mutant: replace object[key] = value with "
        "object[key] = undefined; the checker must detect that b is no longer 2.\n",
        encoding="utf-8",
    )
    print(json.dumps(evidence, indent=2))


if __name__ == "__main__":
    main()
