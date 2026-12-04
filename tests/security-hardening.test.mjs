import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";

// Source-level regressions only. These do not prove deployed controls or runtime compatibility.
const read = path => readFileSync(new URL("../" + path, import.meta.url), "utf8");

function dependencyBlock(lock, key) {
  const snapshots = lock.split(/^snapshots:\s*$/m).at(-1).split(/\r?\n/);
  const start = snapshots.indexOf(`  ${key}:`);
  assert.ok(start >= 0, `Missing dependency snapshot ${key}`);
  let end = start + 1;
  while (end < snapshots.length && !/^  \S/.test(snapshots[end])) end++;
  return snapshots.slice(start, end).join("\n");
}

test("development publication is host-loopback only", () => {
  const compose = read("compose.yaml");
  assert.match(compose, /^\s*- "127\.0\.0\.1:4321:4321"$/m);
  assert.doesNotMatch(compose, /^\s*- ["']?4321:4321["']?$/m);
  assert.match(compose, /pnpm run dev --host 0\.0\.0\.0/);
  assert.match(compose, /http:\/\/localhost:4321/);
});

test("environment exclusions retain non-secret example conventions", () => {
  const lines = read(".gitignore").split(/\r?\n/);
  for (const rule of [".env", ".env.*", "!.env.example", "!.env.*.example"]) assert.ok(lines.includes(rule), rule);
  assert.ok(lines.indexOf("!.env.example") > lines.indexOf(".env.*"));
});

test("Docker context excludes local secrets but retains Astro source", () => {
  const lines = read(".dockerignore").split(/\r?\n/);
  for (const rule of [".git", ".env", ".env.*", "**/.env", "**/.env.*", ".hermes/", ".impeccable/", "**/*.pem", "**/*.key"]) assert.ok(lines.includes(rule), rule);
  for (const forbidden of ["*.astro", "**/*.astro", "src/", "src/**", "public/", "pnpm-workspace.yaml"]) assert.ok(!lines.includes(forbidden), `Required build input excluded: ${forbidden}`);
  const docker = read("Dockerfile");
  const version = JSON.parse(read("package.json")).packageManager;
  assert.ok(docker.includes(`corepack prepare ${version} --activate`));
  assert.doesNotMatch(docker, /pnpm@latest/);
  const manifestCopy = docker.indexOf("COPY package.json pnpm-lock.yaml pnpm-workspace.yaml ./");
  const install = docker.indexOf("RUN pnpm install --frozen-lockfile");
  assert.ok(manifestCopy >= 0 && install >= 0, "Required manifest-copy/install instructions must exist");
  assert.ok(manifestCopy < install);
  assert.match(docker, /COPY --from=base \/app\/dist \/usr\/share\/nginx\/html/);
});

test("generated lock removes affected resolutions and updates both KaTeX parents", () => {
  const lock = read("pnpm-lock.yaml");
  assert.equal((lock.match(/^---\s*$/gm) || []).length, 2, "Preserve pnpm's package-manager and project lock documents");
  for (const key of ["cross-spawn@7.0.6", "cross-spawn@7.1.0", "fflate@0.7.3", "fast-xml-parser@5.12.0", "postcss-selector-parser@6.0.10", "katex@0.16.47"]) {
    assert.ok(!lock.split(/\r?\n/).includes(`  ${key}:`), `Affected resolution remains: ${key}`);
  }
  for (const key of ["rehype-katex@7.0.1", "micromark-extension-math@3.1.0"]) assert.match(dependencyBlock(lock, key), /^      katex: 0\.19\.1$/m);
  assert.match(lock, /^  postcss-selector-parser@7\.1\.7:$/m, "Do not downgrade unaffected consumers");
});

test("referrer policy is early and Netlify controls stay provider-specific", () => {
  const layout = read("src/layouts/PortfolioLayout.astro");
  const policy = layout.indexOf('<meta name="referrer" content="no-referrer" />');
  assert.ok(policy > layout.indexOf('<meta charset="utf-8" />'));
  assert.ok(policy < layout.indexOf("<style is:inline>"));
  const netlify = read("netlify.toml");
  assert.match(netlify, /X-Content-Type-Options = "nosniff"/);
  assert.match(netlify, /Referrer-Policy = "no-referrer"/);
  assert.doesNotMatch(netlify, /unsafe-inline|unsafe-eval|includeSubDomains|preload/);
});

test("maintenance updates do not add automatic merge or wider workflow authority", () => {
  const config = read(".github/dependabot.yml");
  assert.match(config, /package-ecosystem: npm/);
  assert.match(config, /package-ecosystem: github-actions/);
  assert.equal((config.match(/interval: weekly/g) || []).length, 2);
  assert.doesNotMatch(config, /auto-merge|pull_request_target/);
  const workflow = read(".github/workflows/portfolio.yml");
  assert.match(workflow, /persist-credentials: false/);
  assert.match(workflow, /contents: read/);
  assert.match(workflow, /github\.event_name != 'pull_request' && github\.ref == 'refs\/heads\/main'/);
});
