import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import test from "node:test";
import { spawnSync } from "node:child_process";

const workflow = new URL("../.github/workflows/portfolio.yml", import.meta.url);

test("release command failures are not swallowed by log pipelines", () => {
  const source = readFileSync(workflow, "utf8");
  assert.match(source, /defaults:\s*\n\s+run:\s*\n\s+shell: bash/);
  // Match GitHub's explicit-bash invocation, not the implicit bash -e default.
  const explicit = spawnSync("bash", ["--noprofile", "--norc", "-eo", "pipefail", "-c", "false | true"]);
  assert.ifError(explicit.error);
  assert.equal(explicit.status, 1);
  const implicit = spawnSync("bash", ["-e", "-c", "false | true"]);
  assert.ifError(implicit.error);
  assert.equal(implicit.status, 0, "The control must detect the unsafe implicit-shell behavior");
});

test("Pages workflow validates pull requests but only deploys main builds", () => {
  assert.ok(existsSync(workflow), "A build workflow is required for the Astro Pages site");
  const source = readFileSync(workflow, "utf8");
  assert.match(source, /pull_request:\s*\n\s+branches: \[main\]/);
  assert.match(source, /push:\s*\n\s+branches: \[main\]/);
  const guard = "github.event_name != 'pull_request' && github.ref == 'refs/heads/main'";
  const deployStart = source.indexOf("\n  deploy:\n");
  assert.ok(deployStart > 0, "An explicit deploy job must exist");
  const build = source.slice(0, deployStart);
  const deploy = source.slice(deployStart);
  assert.ok(build.includes("name: Upload Pages artifact\n        if: " + guard + "\n"), "Artifact upload must have its own main-only guard");
  assert.ok(deploy.includes("    if: " + guard + "\n"), "The deploy job must have its own main-only guard");
  assert.doesNotMatch(build, /(?:pages|id-token): write/, "Write permissions must not be granted to PR/build jobs");
  assert.match(source, /pnpm install --frozen-lockfile/);
  assert.match(source, /pnpm build/);
  assert.match(source, /node --test tests\/\*\.test\.mjs/);
  assert.match(source, /python3 scripts\/check_internal_links\.py/);
  assert.match(source, /path: dist/);
  assert.match(source, /pages: write/);
  assert.match(source, /id-token: write/);
  assert.doesNotMatch(source, /pull_request_target|contents: write|secrets\./);
  const uses = [...source.matchAll(/uses: ([^\s]+)/g)].map(match => match[1]);
  assert.equal(uses.length, 5);
  for (const action of uses) assert.match(action, /^[\w-]+\/[\w-]+@[0-9a-f]{40}$/);
});
