import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import test from "node:test";

const configUrl = new URL("../netlify.toml", import.meta.url);
const packageUrl = new URL("../package.json", import.meta.url);
const workflowUrl = new URL("../.github/workflows/portfolio.yml", import.meta.url);

test("Netlify uses the validated runtime, package manager and static build output", () => {
  assert.ok(existsSync(configUrl), "Netlify must not inherit the obsolete Node 12 build configuration");
  const parsed = spawnSync("python3", [
    "-c",
    "import json,sys,tomllib; print(json.dumps(tomllib.load(open(sys.argv[1],'rb'))))",
    fileURLToPath(configUrl),
  ], { encoding: "utf8" });
  assert.ifError(parsed.error);
  assert.equal(parsed.status, 0, parsed.stderr);
  const config = JSON.parse(parsed.stdout);
  const pkg = JSON.parse(readFileSync(packageUrl, "utf8"));
  const workflow = readFileSync(workflowUrl, "utf8");
  const nodeVersion = workflow.match(/node-version: "([^"]+)"/)[1];
  const pnpmVersion = workflow.match(/version: "(12\.[^"]+)"/)[1];
  assert.equal(config.build.command, "pnpm build");
  assert.equal(config.build.publish, "dist");
  assert.equal(config.build.environment.NODE_VERSION, nodeVersion);
  assert.equal(pkg.packageManager, "pnpm@" + pnpmVersion);
  assert.equal(config.redirects, undefined, "Static page routes must not be rewritten into an SPA fallback");
});
