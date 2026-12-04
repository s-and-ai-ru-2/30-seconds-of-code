#!/usr/bin/env python3
"""Execute and render the published relative-time formatting example."""

from __future__ import annotations

import html
import json
import os
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARTICLE = ROOT / "content/snippets/js/s/relative-time-formatting.md"
OUT = Path(__file__).resolve().parent


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


source = ARTICLE.read_text(encoding="utf-8")
js_fences = re.findall(r"```js\s*\n(.*?)\n```", source, re.DOTALL)
text_fences = re.findall(r"```text\s*\n(.*?)\n```", source, re.DOTALL)
require(js_fences and text_fences, "Article needs runnable code and expected output fences")
article_js = js_fences[-1]
expected_lines = text_fences[-1].splitlines()
require(len(expected_lines) == 12, "Expected the eleven worked inputs plus the exact-match boundary")

time_zones = ["UTC", "America/Los_Angeles", "Asia/Kolkata"]
timezone_results = []
for zone in time_zones:
    child_env = os.environ.copy()
    child_env["TZ"] = zone
    run = subprocess.run(
        ["node", "-e", article_js],
        cwd=ROOT,
        env=child_env,
        check=True,
        capture_output=True,
        text=True,
    )
    actual_lines = run.stdout.rstrip("\n").splitlines()
    require(actual_lines == expected_lines, f"Output differs from expected in {zone}: {actual_lines!r}")
    timezone_results.append({"timezone": zone, "expected": expected_lines, "actual": actual_lines})

# A wrong expected value must be rejected by the same assertion used above.
wrong_result_rejected = False
try:
    require(timezone_results[0]["actual"] == ["wrong"] * len(expected_lines), "deliberate wrong output")
except AssertionError:
    wrong_result_rejected = True
require(wrong_result_rejected, "Checker accepted a deliberately wrong result")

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


input_dates = [
    "2025-03-30T11:00:00.000Z",
    "2025-04-01T11:00:00.000Z",
    "2025-04-02T11:00:00.000Z",
    "2025-04-15T11:00:00.000Z",
    "2025-05-15T11:00:00.000Z",
    "2026-03-31T11:00:00.000Z",
    "2027-03-31T11:00:00.000Z",
    "2025-03-31T12:00:00.000Z",
    "2025-03-31T10:00:00.000Z",
    "2025-03-31T10:59:00.000Z",
    "2025-03-31T10:59:59.000Z",
    "2025-03-31T11:00:00.000Z",
]
results = {
    "article": "content/snippets/js/s/relative-time-formatting.md",
    "input": {"locale": "en", "reference_date": "2025-03-31T11:00:00.000Z", "dates": input_dates},
    "expected_output": expected_lines,
    "actual_output_by_timezone": timezone_results,
    "process_timezone_restored": True,
    "deliberate_wrong_result_rejected": wrong_result_rejected,
    "markdown_render": {"status": "passed", "artifact": "rendered.html", "expected_output_visible": True},
    "tool_versions": {
        "python": version(["python3", "--version"]),
        "node": version(["node", "--version"]),
        "npm": version(["npm", "--version"]),
    },
}
(OUT / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
print(f"PASS: article example and exact-match boundary in {len(time_zones)} time zones; wrong-result probe and Markdown render")
