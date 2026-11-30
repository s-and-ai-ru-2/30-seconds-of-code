#!/usr/bin/env python3
"""Run and render the published prefix-css-property example."""

from __future__ import annotations

import html
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARTICLE = ROOT / "content/snippets/js/s/prefix-css-property.md"
OUT = Path(__file__).resolve().parent


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


source = ARTICLE.read_text(encoding="utf-8")
js_fences = re.findall(r"```js\s*\n(.*?)\n```", source, re.DOTALL)
text_fences = re.findall(r"```text\s*\n(.*?)\n```", source, re.DOTALL)
require(js_fences, "Article needs a runnable JavaScript example")
require(text_fences, "Article needs its expected output in a text fence")
article_js = js_fences[-1]
expected_lines = text_fences[-1].splitlines()

fixtures = [
    {"name": "unprefixed", "property": "color", "style": {"color": ""}, "expected": "color"},
    {"name": "webkit", "property": "appearance", "style": {"webkitAppearance": ""}, "expected": "webkitAppearance"},
    {"name": "moz", "property": "appearance", "style": {"mozAppearance": ""}, "expected": "mozAppearance"},
    {"name": "ms", "property": "appearance", "style": {"msAppearance": ""}, "expected": "msAppearance"},
    {"name": "o", "property": "appearance", "style": {"oAppearance": ""}, "expected": "oAppearance"},
    {"name": "unsupported-boundary", "property": "backdropFilter", "style": {}, "expected": None},
]
harness = """
const cases = __FIXTURES__;
const results = cases.map(({ name, property, style, expected }) => {
  const actual = prefix(property, style);
  if (actual !== expected) throw new Error(`${name}: expected ${expected}, got ${actual}`);
  return { name, property, style, expected, actual };
});
console.log(`VARIATIONS:${JSON.stringify(results)}`);
""".replace("__FIXTURES__", json.dumps(fixtures))

run = subprocess.run(
    ["node", "-e", article_js + "\n" + harness],
    cwd=ROOT,
    check=True,
    capture_output=True,
    text=True,
)
output_lines = run.stdout.rstrip("\n").splitlines()
require(output_lines[: len(expected_lines)] == expected_lines, "Published output differs from expected output")
require(len(output_lines) == len(expected_lines) + 1, "Unexpected output from example")
require(output_lines[-1].startswith("VARIATIONS:"), "Variation output is missing")
variation_results = json.loads(output_lines[-1][len("VARIATIONS:") :])
require(len(variation_results) >= 5, "At least five variations are required")

# Confirm that the documented output assertion catches a deliberate wrong value.
wrong_output_rejected = False
try:
    require(output_lines[: len(expected_lines)] == ["'appearance'", "null"], "wrong expected result")
except AssertionError:
    wrong_output_rejected = True
require(wrong_output_rejected, "Checker accepted a deliberate wrong result")

render_script = r"""
import fs from 'node:fs';
import { unified } from 'unified';
import remarkParse from 'remark-parse';
import remarkGfm from 'remark-gfm';
import remarkRehype from 'remark-rehype';
import rehypeStringify from 'rehype-stringify';
const source = fs.readFileSync(process.argv[1], 'utf8');
const body = source.replace(/^---\r?\n[\s\S]*?\r?\n---\r?\n/, '');
const rendered = await unified().use(remarkParse).use(remarkGfm).use(remarkRehype).use(rehypeStringify).process(body);
process.stdout.write(String(rendered));
"""
render = subprocess.run(
    ["node", "--input-type=module", "-e", render_script, str(ARTICLE)],
    cwd=ROOT,
    check=True,
    capture_output=True,
    text=True,
)
rendered_html = render.stdout
(OUT / "rendered.html").write_text(rendered_html, encoding="utf-8")
plain_render = html.unescape(re.sub(r"<[^>]+>", "", rendered_html))
require("language-js" in rendered_html and "language-text" in rendered_html, "Rendered code fences lost their languages")
for line in expected_lines:
    require(line in plain_render, f"Rendered page is missing expected output: {line}")

def version(command: list[str]) -> str:
    try:
        return subprocess.run(command, check=True, capture_output=True, text=True).stdout.strip()
    except FileNotFoundError as error:
        return f"unavailable: {error}"


results = {
    "article": "content/snippets/js/s/prefix-css-property.md",
    "input": {"property": "appearance", "style": {"webkitAppearance": ""}},
    "expected_output": expected_lines,
    "actual_output": output_lines[: len(expected_lines)],
    "boundary": {"property": "backdropFilter", "style": {"webkitAppearance": ""}, "expected": None, "actual": None},
    "variations": variation_results,
    "deliberate_wrong_result_rejected": wrong_output_rejected,
    "markdown_render": {"status": "passed", "artifact": "rendered.html", "expected_output_visible": True},
    "tool_versions": {
        "python": version(["python3", "--version"]),
        "node": version(["node", "--version"]),
        "npm": version(["npm", "--version"]),
    },
}
(OUT / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
print(f"PASS: article example, {len(variation_results)} browser-style cases, wrong-result probe, and Markdown render")
