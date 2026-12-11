import assert from "node:assert/strict";
import { createRequire } from "node:module";
import test from "node:test";

// Exercise the actual Astro -> SVGO dependency, not an unrelated direct install.
const require = createRequire(import.meta.url);
const fromAstro = createRequire(require.resolve("astro/package.json"));
const fromSvgo = createRequire(fromAstro.resolve("svgo"));
const selector = fromSvgo("css-what");

test("SVGO selector dependency preserves escaped structural delimiters", () => {
  const output = selector.stringify(selector.parse(".scope\\{\\} body"));
  assert.notEqual(output, ".scope{} body");
  assert.deepEqual(selector.parse(output), selector.parse(".scope\\{\\} body"));
});

test("SVGO selector parser and serializer handle deeply nested untrusted selectors", () => {
  const input = ":not(".repeat(10000) + "a" + ")".repeat(10000);
  const ast = selector.parse(input);
  assert.equal(selector.stringify(ast), input);
});

test("SVGO and its css-select consumer preserve matching styled SVG artwork", () => {
  const { optimize } = fromAstro("svgo");
  const input = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><style>.kept{fill:#123456}.unused{fill:red}</style><g><path class="kept" d="M0 0h24v24H0z"/></g></svg>';
  const result = optimize(input);
  assert.equal(result.error, undefined);
  assert.match(result.data, /viewBox="0 0 24 24"/);
  assert.match(result.data, /#123456/);
  assert.match(result.data, /<path/);
  assert.doesNotMatch(result.data, /unused|fill:red/);
});
