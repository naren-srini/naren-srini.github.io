import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import sharp from "sharp";

const read = path => readFile(new URL(`../${path}`, import.meta.url));

test("shared portfolio head uses fresh branded favicon URLs", async () => {
  const layout = (await read("src/layouts/PortfolioLayout.astro")).toString();
  assert.match(layout, /href="\/favicon-ns\.svg"[^>]*type="image\/svg\+xml"/);
  assert.match(layout, /href="\/favicon-ns-32\.png"/);
  assert.match(layout, /href="\/apple-touch-icon-ns\.png"/);
  assert.doesNotMatch(layout, /rel="icon"[^>]*href="\/mark\.svg"/);
});

test("outlined ns favicon renders at tab size without font dependencies", async () => {
  const source = await read("public/favicon-ns.svg");
  const svg = source.toString();
  assert.match(svg, /data-monogram="ns"/);
  assert.doesNotMatch(svg, /<(?:text|image|script)\b/i);
  assert.deepEqual(await read("public/mark.svg"), source, "legacy mark must not retain the old identity");
  const { data, info } = await sharp(source).resize(16, 16).ensureAlpha().raw().toBuffer({ resolveWithObject: true });
  assert.equal(info.width, 16);
  assert.equal(info.height, 16);
  let cobalt = 0, white = 0;
  for (let i = 0; i < data.length; i += info.channels) {
    if (data[i] === 23 && data[i + 1] === 87 && data[i + 2] === 220 && data[i + 3] > 240) cobalt++;
    if (data[i] > 240 && data[i + 1] > 240 && data[i + 2] > 240 && data[i + 3] > 240) white++;
  }
  assert.ok(cobalt > 20, "cobalt field survives 16px rasterization");
  assert.ok(white > 0, "outlined initials survive 16px rasterization");
});

test("bitmap favicon and touch fallbacks have valid declared sizes", async () => {
  assert.equal((await sharp(await read("public/favicon-ns-32.png")).metadata()).width, 32);
  const touch = await sharp(await read("public/apple-touch-icon-ns.png")).metadata();
  assert.equal(touch.width, 180);
  assert.equal(touch.height, 180);
  const ico = await read("public/favicon.ico");
  assert.equal(ico.readUInt16LE(0), 0);
  assert.equal(ico.readUInt16LE(2), 1);
  const count = ico.readUInt16LE(4);
  assert.equal(count, 4);
  const sizes = [];
  for (let i = 0; i < count; i++) {
    const offset = 6 + i * 16;
    const width = ico[offset] || 256;
    assert.equal(ico[offset + 1] || 256, width);
    sizes.push(width);
    const length = ico.readUInt32LE(offset + 8);
    const start = ico.readUInt32LE(offset + 12);
    assert.ok(length > 0 && start + length <= ico.length);
  }
  assert.deepEqual(sizes.sort((a, b) => a - b), [16, 32, 48, 64]);
});
