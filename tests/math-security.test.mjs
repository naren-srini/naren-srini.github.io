import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { existsSync, readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { dirname, resolve } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";
import { markdownConfigDefaults, unified } from "@astrojs/markdown-remark";
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";

const require = createRequire(import.meta.url);
const fromRemark = createRequire(require.resolve("remark-math"));
const parents = [
  ["rehype-katex", require.resolve("rehype-katex")],
  ["micromark-extension-math", fromRemark.resolve("micromark-extension-math")],
];

for (const [name, entry] of parents) {
  test(`${name} resolves the patched renderer and preserves inline/display MathML`, () => {
    const renderer = createRequire(entry)("katex");
    assert.equal(renderer.version, "0.19.1");
    for (const displayMode of [false, true]) {
      const html = renderer.renderToString(String.raw`x^2+\frac{1}{2}`, { displayMode, trust: false });
      assert.match(html, /class="katex"/);
      assert.match(html, /katex-mathml/);
      assert.match(html, /<math/);
      assert.match(html, /<annotation/);
      assert.equal(html.includes("katex-display"), displayMode);
    }
  });

  for (const [label, condition] of [["CommonJS", "require"], ["production ESM", "import"]]) {
    test(`${name} ${label} rejects polluted inherited trust in an isolated process`, () => {
      const fromParent = createRequire(entry);
      const manifestPath = fromParent.resolve("katex/package.json");
      const manifest = JSON.parse(readFileSync(manifestPath, "utf8"));
      assert.equal(manifest.name, "katex");
      assert.equal(manifest.version, "0.19.1");
      // Resolve both artifacts from this parent's installed package exports,
      // never from the root dependency or a guessed dist filename.
      const exports = manifest.exports["."];
      for (const mode of ["require", "import"]) {
        assert.equal(typeof exports[mode].default, "string");
        assert.match(exports[mode].default, /^\.\//);
      }
      assert.notEqual(exports.import.default, exports.require.default, "ESM must exercise a distinct artifact");
      assert.equal(fromParent.resolve("katex"), resolve(dirname(manifestPath), exports.require.default));
      const renderer = resolve(dirname(manifestPath), exports[condition].default);
      assert.ok(existsSync(renderer), "The exported renderer artifact must be installed");
      const probe = fileURLToPath(new URL("./fixtures/katex-prototype-probe.cjs", import.meta.url));
      const result = spawnSync(process.execPath, [probe, renderer, condition], {
        encoding: "utf8", timeout: 10000, maxBuffer: 128 * 1024,
      });
      assert.ifError(result.error);
      assert.equal(result.status, 0, result.stderr);
      assert.equal(result.stdout, `${condition}: inherited-trust-rejected; legitimate-math-preserved\n`);
    });
  }
}

test("Markdown malformed-math fallback is escaped while ordinary content survives", async () => {
  const pipeline = unified({ remarkPlugins: [remarkMath], rehypePlugins: [rehypeKatex] });
  const renderer = await pipeline.createRenderer({ ...markdownConfigDefaults });
  // An unclosed denominator is a structural parse error, unlike an unknown
  // macro that KaTeX can recover as colored text with throwOnError:false.
  const result = await renderer.render(String.raw`Before $\frac{1}{<img src=x onerror=alert(1)>$ after.`);
  assert.match(result.code, /katex-error/);
  assert.match(result.code, /Before/);
  assert.match(result.code, /after/);
  assert.doesNotMatch(result.code, /<img\b/);
});

test("KaTeX CSS references packaged font files", () => {
  const cssPath = require.resolve("katex/dist/katex.css");
  const css = readFileSync(cssPath, "utf8");
  const fonts = [...css.matchAll(/url\(["']?([^\s)"']+)["']?\)/g)]
    .map(match => match[1]).filter(path => path.startsWith("fonts/"));
  assert.ok(fonts.length > 0, "Font assertions must not pass vacuously");
  for (const font of fonts) assert.ok(existsSync(resolve(dirname(cssPath), font)), font);
});
