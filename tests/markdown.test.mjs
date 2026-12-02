import test from "node:test";
import assert from "node:assert/strict";
import { markdownConfigDefaults, unified } from "@astrojs/markdown-remark";
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";

test("Configured Markdown pipeline renders math and fenced code without a published demo article", async () => {
  const pipeline = unified({ remarkPlugins: [remarkMath], rehypePlugins: [rehypeKatex] });
  const processor = await pipeline.createRenderer({ ...markdownConfigDefaults, shikiConfig: { themes: { light: "min-light", dark: "night-owl" } } });
  const rendered = await processor.render("Inline $x^2$\n\n$$\nx+y\n$$\n\n```python\nprint('hello')\n```\n");
  assert.match(rendered.code, /class="katex"/);
  assert.match(rendered.code, /katex-display/);
  assert.match(rendered.code, /<pre/);
  assert.match(rendered.code, /hello/);
});
