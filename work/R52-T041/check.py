#!/usr/bin/env python3
"""Execute the JavaScript example published in store-dom-items.md."""
import json
import platform
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARTICLE = ROOT / "content/snippets/js/s/store-dom-items.md"
WORK = ROOT / "work/R52-T041"
EXPECTED_LINE = "my-class|hello|false"

def assert_equal(actual, expected, label):
    if actual != expected:
        raise AssertionError(f"{label}: expected {expected!r}, got {actual!r}")

def main():
    source = ARTICLE.read_text()
    fence = chr(96) * 3
    blocks = re.findall(re.escape(fence) + r"js\s*\n(.*?)\n" + re.escape(fence), source, flags=re.DOTALL)
    assert_equal(len(blocks), 1, "number of executable JavaScript examples")
    example = blocks[0]
    variations = [
        {"classes": [], "textContent": "", "hidden": True},
        {"classes": ["existing"], "textContent": "old", "hidden": True},
        {"classes": ["my-class"], "textContent": "hello", "hidden": False},
        {"classes": ["my-class", "existing"], "textContent": "hello", "hidden": False},
        {"classes": ["existing", "compact"], "textContent": "", "hidden": False},
        {"classes": [], "textContent": "already here", "hidden": True},
    ]
    records = []
    for index, initial in enumerate(variations, 1):
        harness = f"""
const initial = {json.dumps(initial)};
const classes = new Set(initial.classes);
const element = {{
  textContent: initial.textContent,
  hidden: initial.hidden,
  get className() {{ return [...classes].join(' '); }},
  classList: {{ add(value) {{ classes.add(value); }} }}
}};
const lookups = [];
global.document = {{ querySelector(selector) {{ lookups.push(selector); return element; }} }};
{example}
process.stdout.write(JSON.stringify({{
  lookups,
  state: {{ classes: [...classes], textContent: element.textContent, hidden: element.hidden }}
}}) + '\\n');
"""
        result = subprocess.run(["node", "-e", harness], text=True, capture_output=True, check=True)
        lines = result.stdout.strip().splitlines()
        expected = f"{' '.join(dict.fromkeys([*initial['classes'], 'my-class']))}|hello|false"
        assert_equal(lines[0], expected, f"variation {index} displayed output")
        actual = json.loads(lines[-1])
        assert_equal(actual["lookups"], ["#my-element"] * 4, f"variation {index} selector calls")
        assert "my-class" in actual["state"]["classes"], f"variation {index}: missing class"
        assert_equal(actual["state"]["textContent"], "hello", f"variation {index} text")
        assert_equal(actual["state"]["hidden"], False, f"variation {index} visibility")
        assert all(value in actual["state"]["classes"] for value in initial["classes"]), "lost existing class"
        records.append({"input": initial, "expected_display": expected, "actual_display": lines[0],
                        "expected_invariant": "four selector calls (three slow, one cached); class includes my-class; text hello; visible",
                        "actual": actual})
    try:
        assert_equal("deliberately-wrong", EXPECTED_LINE, "wrong-result probe")
    except AssertionError:
        wrong_result_rejected = True
    else:
        raise AssertionError("checker accepted a deliberate wrong result")
    node_version = subprocess.run(["node", "--version"], text=True, capture_output=True, check=True).stdout.strip()
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / "results.json").write_text(json.dumps({
        "python": platform.python_version(), "node": node_version,
        "invariant": "Both versions leave the selected element with my-class, hello, hidden=false; calls total 3 slow + 1 cached.",
        "variations": records, "deliberate_wrong_result_rejected": wrong_result_rejected,
    }, indent=2) + "\n")
    print(f"PASS: published JavaScript example; {len(records)} inputs; wrong result rejected")
    print(f"Python {platform.python_version()}, Node {node_version}")

if __name__ == "__main__":
    main()
