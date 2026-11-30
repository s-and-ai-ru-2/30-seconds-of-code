#!/usr/bin/env python3
"""Execute the JavaScript published in enum.md and record bounded comparisons."""

from __future__ import annotations

import html
import json
import re
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
ARTICLE = ROOT / "content/snippets/js/s/enum.md"
OUT_DIR = Path(__file__).resolve().parent


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


source = ARTICLE.read_text(encoding="utf-8")
js_match = re.search(r"```js\s*\n(.*?)\n```", source, re.DOTALL)
text_match = re.search(r"```text\s*\n(.*?)\n```", source, re.DOTALL)
require(js_match is not None, "Article must contain a runnable JavaScript fence")
require(text_match is not None, "Article must publish its expected output in a text fence")
article_js = js_match.group(1)
expected_lines = text_match.group(1).splitlines()

fixtures = [
    [],
    ["only"],
    ["first", "second"],
    ["north", "east", "south"],
    ["red", "green", "blue", "amber", "violet"],
    ["a", "b", "c", "d", "e", "f", "g", "h", "i", "j"],
]
variation_harness = """
const variationInputs = __FIXTURES__;
const variationResults = variationInputs.map(keys => {
  const objectEnum = Object.freeze(
    Object.fromEntries(keys.map((key, index) => [key, index]))
  );
  const classEnum = new Enum(...keys);
  const objectEntries = Object.entries(objectEnum);
  const classEntries = Object.entries(classEnum);
  const classValues = [...classEnum];
  const result = {
    keys,
    objectEntries,
    classEntries,
    classValues,
    objectFrozen: Object.isFrozen(objectEnum),
    classFrozen: Object.isFrozen(classEnum),
    equal: JSON.stringify(objectEntries) === JSON.stringify(classEntries)
      && JSON.stringify(keys) === JSON.stringify(classValues)
  };
  if (!result.objectFrozen || !result.classFrozen || !result.equal) {
    throw new Error(`Enum comparison failed for ${JSON.stringify(keys)}`);
  }
  return result;
});
console.log(`VARIATIONS:${JSON.stringify(variationResults)}`);
""".replace("__FIXTURES__", json.dumps(fixtures))

run = subprocess.run(
    ["node", "-e", article_js + "\n" + variation_harness],
    cwd=ROOT,
    check=True,
    capture_output=True,
    text=True,
)
output_lines = run.stdout.rstrip("\n").splitlines()
require(output_lines[: len(expected_lines)] == expected_lines, "Published output differs from the article's expected output")
require(len(output_lines) == len(expected_lines) + 1, "Unexpected output after the published example")
prefix = "VARIATIONS:"
require(output_lines[-1].startswith(prefix), "Variation results were not emitted")
variation_results = json.loads(output_lines[-1][len(prefix) :])
require(len(variation_results) >= 5, "At least five bounded variations are required")

# Prove the checker rejects an intentionally incorrect expected result.
deliberately_wrong = expected_lines.copy()
deliberately_wrong[0] = "[]"
wrong_result_rejected = False
try:
    require(output_lines[: len(expected_lines)] == deliberately_wrong, "Deliberate wrong-result probe")
except AssertionError:
    wrong_result_rejected = True
require(wrong_result_rejected, "Checker accepted a deliberate wrong expected result")

render_script = r"""
import fs from 'node:fs';
import { unified } from 'unified';
import remarkParse from 'remark-parse';
import remarkGfm from 'remark-gfm';
import remarkRehype from 'remark-rehype';
import rehypeStringify from 'rehype-stringify';
const source = fs.readFileSync(process.argv[1], 'utf8');
const body = source.replace(/^---\r?\n[\s\S]*?\r?\n---\r?\n/, '');
const rendered = await unified()
  .use(remarkParse)
  .use(remarkGfm)
  .use(remarkRehype)
  .use(rehypeStringify)
  .process(body);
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
OUT_DIR.mkdir(parents=True, exist_ok=True)
(OUT_DIR / "rendered.html").write_text(rendered_html, encoding="utf-8")
plain_render = html.unescape(re.sub(r"<[^>]+>", "", rendered_html))
require("language-js" in rendered_html and "language-text" in rendered_html, "Rendered output must retain both code fence languages")
for line in expected_lines:
    require(line in plain_render, f"Rendered page is missing expected output: {line}")

versions = {
    "python": subprocess.run(["python3", "--version"], check=True, capture_output=True, text=True).stdout.strip(),
    "node": subprocess.run(["node", "--version"], check=True, capture_output=True, text=True).stdout.strip(),
}
try:
    npm_probe = subprocess.run(["npm", "--version"], check=False, capture_output=True, text=True)
    versions["npm"] = npm_probe.stdout.strip() if npm_probe.returncode == 0 else f"unavailable: {npm_probe.stderr.strip()}"
except OSError as error:
    versions["npm"] = f"unavailable: {error}"
results = {
    "article": str(ARTICLE.relative_to(ROOT)),
    "input": {
        "days": ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"],
        "boundary": [],
    },
    "expected_output": expected_lines,
    "actual_output": output_lines[: len(expected_lines)],
    "variations": variation_results,
    "deliberate_wrong_result_rejected": wrong_result_rejected,
    "markdown_render": {
        "status": "passed",
        "checked_code_fences": ["js", "text"],
        "expected_output_visible": True,
        "artifact": "rendered.html",
    },
    "tool_versions": versions,
}
(OUT_DIR / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
print(f"PASS: published example, {len(variation_results)} bounded variations, wrong-result probe, and Markdown render")
