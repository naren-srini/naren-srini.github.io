// Crop a full-document browser capture to a measured component rectangle.
import sharp from "sharp";
import { resolve, sep } from "node:path";
const [source, target, rawBox] = process.argv.slice(2);
const review = resolve(".impeccable/review") + sep;
if (!source || !target || !rawBox || !resolve(source).startsWith(review) || !resolve(target).startsWith(review)) {
  throw new Error("Capture inputs and output must be inside .impeccable/review.");
}
const box = JSON.parse(rawBox);
if (
  box === null || typeof box !== "object" || Array.isArray(box) ||
  ![box.x, box.y, box.width, box.height].every(Number.isFinite) ||
  box.width <= 0 || box.height <= 0
) {
  throw new Error("Invalid component capture rectangle.");
}
const area = {
  left: Math.floor(box.x),
  top: Math.floor(box.y),
  width: Math.ceil(box.x + box.width) - Math.floor(box.x),
  height: Math.ceil(box.y + box.height) - Math.floor(box.y),
};
if (!Object.values(area).every(Number.isSafeInteger) || area.left < 0 || area.top < 0 || area.width <= 0 || area.height <= 0 || ![box.width, box.height].every((size) => Number.isSafeInteger(Math.ceil(size)) && Math.ceil(size) > 0)) {
  throw new Error("Invalid component capture rectangle.");
}
await sharp(source).extract(area).png().toFile(target);
process.stdout.write(JSON.stringify({ componentCapture: target, ...area }) + "\n");
