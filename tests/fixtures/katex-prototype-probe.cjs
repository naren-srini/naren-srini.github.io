// Executed in a separate Node process by the math regression suite.
const assert = require("node:assert/strict");
const katex = require(process.argv[2]);
const attacks = [
  [String.raw`\href{javascript:alert(1)}{probe}`, /href="javascript:/],
  [String.raw`\htmlClass{security-probe}{x}`, /class="[^"]*\bsecurity-probe\b/],
];
assert.equal(katex.version, "0.19.1");
// Positive controls show that these assertions detect explicitly trusted output.
for (const [input, unsafe] of attacks) {
  assert.match(katex.renderToString(input, { trust: true, strict: "ignore" }), unsafe);
}
assert.equal(Object.hasOwn(Object.prototype, "trust"), false);
Object.defineProperty(Object.prototype, "trust", { value: true, configurable: true, writable: true });
try {
  // Inherited prototype pollution must not enable an absent own trust setting.
  for (const [input, unsafe] of attacks) {
    assert.doesNotMatch(katex.renderToString(input, { strict: "ignore" }), unsafe);
  }
  const benign = katex.renderToString(String.raw`x^2+\frac{1}{2}`, {});
  assert.match(benign, /class="katex"/);
  assert.match(benign, /<math/);
} finally {
  delete Object.prototype.trust;
}
assert.equal(Object.hasOwn(Object.prototype, "trust"), false);
process.stdout.write("inherited-trust-rejected; legitimate-math-preserved\n");
