import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdir, mkdtemp, rm } from "node:fs/promises";
import { join } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";
import sharp from "sharp";

const root = fileURLToPath(new URL("../", import.meta.url));
await mkdir(join(root, ".impeccable/review"), { recursive: true });

for (const { name, box, invalid } of [
  {
    name: "fractional rectangle includes its right and bottom edges",
    box: { x: 10.75, y: 11.8, width: 20.5, height: 20.4 },
  },
  {
    name: "integer rectangle retains its exact dimensions",
    box: { x: 10, y: 11, width: 20, height: 20 },
  },
  ...["width", "height"].flatMap((dimension) =>
    [0, -0.5].map((value) => ({
      name: `${dimension} ${value} remains invalid at a fractional origin`,
      box: { x: 10.75, y: 11.8, width: 20.5, height: 20.4, [dimension]: value },
      invalid: true,
    })),
  ),
  ...[["x", 10], ["y", 11], ["width", 20], ["height", 20]].flatMap(([field, number]) =>
    [String(number), true].map((value) => ({
      name: `${field} rejects a ${typeof value} value`,
      box: { x: 10.75, y: 11.8, width: 20.5, height: 20.4, [field]: value },
      invalid: true,
    })),
  ),
  {
    name: "null rectangle is rejected with the validation error",
    box: null,
    invalid: true,
  },
]) {
  test(name, async () => {
    const fixture = await mkdtemp(join(root, ".impeccable/review/test-crop-"));
    try {
      const source = join(fixture, "source.png");
      const target = join(fixture, "crop.png");
      await sharp({
        create: {
          width: 64,
          height: 64,
          channels: 4,
          background: { r: 40, g: 80, b: 120, alpha: 1 },
        },
      }).png().toFile(source);

      const result = spawnSync(
        process.execPath,
        [join(root, "scripts/crop_capture.mjs"), source, target, JSON.stringify(box)],
        { cwd: root, encoding: "utf8" },
      );
      assert.ifError(result.error);
      if (invalid) {
        assert.equal(result.status, 1, "invalid dimensions must be rejected");
        assert.match(result.stderr, /Invalid component capture rectangle\./);
        assert.equal(result.stdout, "");
        return;
      }
      assert.equal(result.status, 0, result.stderr);
      assert.equal(result.stderr, "");

      const reported = JSON.parse(result.stdout);
      const metadata = await sharp(target).metadata();
      const left = Math.floor(box.x);
      const top = Math.floor(box.y);
      const width = Math.ceil(box.x + box.width) - left;
      const height = Math.ceil(box.y + box.height) - top;
      assert.deepEqual(
        { reported, png: { format: metadata.format, width: metadata.width, height: metadata.height } },
        { reported: { componentCapture: target, left, top, width, height }, png: { format: "png", width, height } },
      );
    } finally {
      await rm(fixture, { recursive: true, force: true });
    }
  });
}
