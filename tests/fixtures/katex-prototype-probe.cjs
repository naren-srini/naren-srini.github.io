// Executed in a separate Node process for each parent and export condition.
const assert = require("node:assert/strict");
const { pathToFileURL } = require("node:url");

async function run() {
  const condition = process.argv[3];
  assert.ok(["require", "import"].includes(condition), "An explicit export condition is required");
  // Complete ESM loading before polluting the prototype, just as for CommonJS.
  const katex = condition === "import"
    ? (await import(pathToFileURL(process.argv[2]).href)).default
    : require(process.argv[2]);
  const attacks = [
    [String.raw`\href{javascript:alert(1)}{probe}`, /href="javascript:/],
    [String.raw`\htmlClass{security-probe}{x}`, /class="[^"]*\bsecurity-probe\b/],
  ];
  assert.equal(katex.version, "0.19.1");
  // Positive controls show that these assertions detect explicitly trusted output.
  for (const [input, unsafe] of attacks) {
    assert.match(katex.renderToString(input, { trust: true, strict: "ignore" }), unsafe);
  }
  const originalTrust = Object.getOwnPropertyDescriptor(Object.prototype, "trust");
  assert.equal(originalTrust, undefined, "Each probe must start with an unpolluted prototype");
  Object.defineProperty(Object.prototype, "trust", { value: true, configurable: true, writable: true });
  try {
    // Inherited prototype pollution must not enable an absent own trust setting.
    for (const [input, unsafe] of attacks) {
      assert.doesNotMatch(katex.renderToString(input, { strict: "ignore" }), unsafe);
      assert.doesNotMatch(katex.renderToString(input, { trust: false, strict: "ignore" }), unsafe);
      assert.match(katex.renderToString(input, { trust: true, strict: "ignore" }), unsafe);
    }
    for (const displayMode of [false, true]) {
      const benign = katex.renderToString(String.raw`x^2+\frac{1}{2}`, { displayMode });
      assert.match(benign, /class="katex"/);
      assert.match(benign, /katex-mathml/);
      assert.match(benign, /<math/);
      assert.match(benign, /<annotation/);
      assert.equal(benign.includes("katex-display"), displayMode);
    }
  } finally {
    if (originalTrust) Object.defineProperty(Object.prototype, "trust", originalTrust);
    else delete Object.prototype.trust;
  }
  assert.equal(Object.hasOwn(Object.prototype, "trust"), false);
  process.stdout.write(`${condition}: inherited-trust-rejected; legitimate-math-preserved\n`);
}

run().catch(error => {
  process.stderr.write(`${error instanceof Error ? error.stack : String(error)}\n`);
  process.exitCode = 1;
});
