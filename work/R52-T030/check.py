#!/usr/bin/env python3
"""Execute the actual asynchronous code fences in the article and mutation-test them."""
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
ARTICLE = ROOT / "content/snippets/js/s/create-directory-if-not-exists.md"
EVIDENCE = Path(__file__).resolve().parent


def run(command, cwd):
    return subprocess.run(command, cwd=cwd, text=True, capture_output=True, check=True)


def main():
    text = ARTICLE.read_text(encoding="utf-8")
    section = re.search(r"^## Asynchronous approach\s*$([\s\S]*?)(?=^## |\Z)", text, re.M)
    assert section, "Asynchronous approach section missing"
    examples = re.findall(r"```js\s*\n([\s\S]*?)\n```", section.group(1))
    assert len(examples) >= 2, "Worked and boundary code fences are required"
    source, boundary = examples[:2]
    assert "createDirIfNotExists('test')" in source
    assert ".then(() => undefined)" in source and ".catch(() => mkdir(dir))" in source
    assert "createDirIfNotExists('existing-file')" in boundary
    implementation = source.replace("createDirIfNotExists('test');", "")
    assert implementation != source

    with tempfile.TemporaryDirectory(prefix="r52-t030-") as tmp:
        work = Path(tmp)
        (work / "worked.mjs").write_text(
            implementation + "\nawait createDirIfNotExists('test');"
            + "\nconst fs = await import('node:fs/promises');"
            + "\nconst firstCreated = (await fs.stat('test')).isDirectory();"
            + "\nconst second = await createDirIfNotExists('test');"
            + "\nconsole.log(JSON.stringify({ firstCreated, secondResult: second === undefined ? 'undefined' : String(second) }));\n",
            encoding="utf-8")
        worked = json.loads(run(["node", "worked.mjs"], work).stdout.strip())
        worked_expected = {"firstCreated": True, "secondResult": "undefined"}
        assert worked == worked_expected, (worked_expected, worked)

        (work / "existing-file").write_text("content", encoding="utf-8")
        (work / "boundary.mjs").write_text(
            implementation + "\n" + boundary
            + "\nconst fs = await import('node:fs/promises');"
            + "\nconst stat = await fs.stat('existing-file');"
            + "\nconsole.log(JSON.stringify({ isFile: stat.isFile(), content: await fs.readFile('existing-file', 'utf8') }));\n",
            encoding="utf-8")
        boundary_actual = json.loads(run(["node", "boundary.mjs"], work).stdout.strip())
        boundary_expected = {"isFile": True, "content": "content"}
        assert boundary_actual == boundary_expected, (boundary_expected, boundary_actual)

        mutant = implementation.replace(".catch(() => mkdir(dir))", ".catch(() => undefined)")
        assert mutant != implementation
        (work / "mutant.mjs").write_text(
            mutant + "\nawait createDirIfNotExists('mutant-test');"
            + "\nconst fs = await import('node:fs/promises');"
            + "\nconsole.log(JSON.stringify({ created: await fs.access('mutant-test').then(() => true, () => false) }));\n",
            encoding="utf-8")
        mutant_actual = json.loads(run(["node", "mutant.mjs"], work).stdout.strip())
        mutant_expected = {"created": False}
        assert mutant_actual == mutant_expected, (mutant_expected, mutant_actual)

        evidence = {
            "article": "content/snippets/js/s/create-directory-if-not-exists.md",
            "worked_input": "createDirIfNotExists('test')",
            "worked_expected": worked_expected, "worked_actual": worked,
            "boundary_input": "existing-file contains 'content'",
            "boundary_expected": boundary_expected, "boundary_actual": boundary_actual,
            "mutant_operation": ".catch(() => mkdir(dir)) -> .catch(() => undefined)",
            "mutant_expected": mutant_expected, "mutant_actual": mutant_actual,
            "node_version": run(["node", "--version"], work).stdout.strip(),
            "python_version": sys.version.split()[0],
            "npm_version": run(["npm", "--version"], work).stdout.strip(),
        }
        EVIDENCE.mkdir(parents=True, exist_ok=True)
        (EVIDENCE / "results.json").write_text(json.dumps(evidence, indent=2) + "\n")
        (EVIDENCE / "inputs.md").write_text(
            "# R52-T030 check evidence\n\n"
            "- Worked input: `createDirIfNotExists('test')`\n"
            "- Expected: creates `test`; repeat call resolves to `undefined`\n"
            "- Boundary: existing accessible file `existing-file` retains its type and contents\n"
            "- Mutant: replace `.catch(() => mkdir(dir))` with `.catch(() => undefined)`\n"
            "- Expected mutant result: missing directory is not created\n")
    print("PASS: article fences, boundary behavior and mutation detection")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except subprocess.CalledProcessError as error:
        print(error.stdout, end="", file=sys.stdout)
        print(error.stderr, end="", file=sys.stderr)
        raise
