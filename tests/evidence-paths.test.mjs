import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { spawnSync } from "node:child_process";
import test from "node:test";

for (const [file, variable, override] of [
  ["test_connect_browser.py", "CAPTURE", "REVISION_EVIDENCE"],
  ["test_theme_switch.py", "EVIDENCE", "THEME_EVIDENCE"],
]) {
  test(`${file} uses a portable scratch default and honors its override`, () => {
    const source = readFileSync(new URL(file, import.meta.url), "utf8");
    assert.doesNotMatch(source, /\/Users\//, "Local evidence paths must not leak into clean Linux CI");
    // Evaluate only the committed repository's evidence assignment in an isolated
    // test subprocess, never page/user data or fetched code. Avoid importing the
    // browser test module so this regression needs no Playwright dependency.
    const probe = `import ast, os, pathlib, tempfile\nsource = ${JSON.stringify(source)}\nnode = next(n for n in ast.parse(source).body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == '${variable}' for t in n.targets))\nvalue = eval(compile(ast.Expression(node.value), '<evidence-path>', 'eval'), {'Path': pathlib.Path, 'os': os, 'tempfile': tempfile})\nassert value.is_relative_to(pathlib.Path(tempfile.gettempdir())), value\nos.environ['${override}'] = str(pathlib.Path(tempfile.gettempdir()) / 'explicit-evidence')\nassert eval(compile(ast.Expression(node.value), '<evidence-path>', 'eval'), {'Path': pathlib.Path, 'os': os, 'tempfile': tempfile}) == pathlib.Path(os.environ['${override}'])\n`;
    const env = { ...process.env };
    delete env[override];
    const result = spawnSync("python3", ["-c", probe], { env, encoding: "utf8" });
    assert.equal(result.status, 0, result.stderr || result.error?.message);
  });
}
