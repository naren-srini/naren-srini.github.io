import test from 'node:test';
import assert from 'node:assert/strict';
import { copyFileSync, mkdirSync, mkdtempSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';

const project = fileURLToPath(new URL('../', import.meta.url));
const review = path.join(project, '.impeccable', 'review');

function fixture(t) {
  mkdirSync(review, { recursive: true });
  const root = mkdtempSync(path.join(review, 'internal-links-'));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  mkdirSync(path.join(root, 'scripts'));
  mkdirSync(path.join(root, 'dist', 'assets'), { recursive: true });
  copyFileSync(path.join(project, 'scripts', 'check_internal_links.py'), path.join(root, 'scripts', 'check_internal_links.py'));
  writeFileSync(path.join(root, 'package.json'), '{}');
  return root;
}

function check(root) {
  const result = spawnSync('python3', ['scripts/check_internal_links.py'], {
    cwd: root,
    encoding: 'utf8',
  });
  assert.ifError(result.error);
  assert.equal(result.signal, null);
  assert.equal(result.stderr, '');
  return { status: result.status, report: JSON.parse(result.stdout) };
}

test('real CLI accepts built pages, decoded fragments, assets, and contained symlinks', (t) => {
  const root = fixture(t);
  mkdirSync(path.join(root, 'dist', 'guide'));
  writeFileSync(path.join(root, 'dist', 'index.html'), '<a href="/guide/#intro">Guide</a><a href="#top%20section">Top</a><a href="/assets/my%20report.pdf">Report</a><a href="/assets/copy.pdf">Copy</a><h1 id="top section">Home</h1>');
  writeFileSync(path.join(root, 'dist', 'guide', 'index.html'), '<h1 id="intro">Guide</h1><a href="/">Home</a>');
  writeFileSync(path.join(root, 'dist', 'assets', 'my report.pdf'), 'asset');
  symlinkSync('my report.pdf', path.join(root, 'dist', 'assets', 'copy.pdf'));

  assert.deepEqual(check(root), {
    status: 0,
    report: { html_pages: 2, distinct_local_targets: 5, broken: [] },
  });
});

test('real CLI rejects a nonexistent fragment', (t) => {
  const root = fixture(t);
  writeFileSync(path.join(root, 'dist', 'index.html'), '<a href="/#missing">Missing</a>');

  assert.deepEqual(check(root), {
    status: 1,
    report: {
      html_pages: 1,
      distinct_local_targets: 1,
      broken: [{ source: '/', href: '/#missing', reason: 'Missing fragment' }],
    },
  });
});

for (const [name, href, symlink] of [
  ['encoded traversal', '/%2e%2e/package.json', false],
  ['symlinked asset', '/assets/package.json', true],
]) {
  test(`real CLI rejects an outside repository file reached by ${name}`, (t) => {
    const root = fixture(t);
    writeFileSync(path.join(root, 'dist', 'index.html'), `<a href="${href}">Outside</a>`);
    if (symlink) {
      symlinkSync('../../package.json', path.join(root, 'dist', 'assets', 'package.json'));
    }

    const result = check(root);
    assert.equal(result.status, 1, JSON.stringify(result.report));
    assert.deepEqual(result.report, {
      html_pages: 1,
      distinct_local_targets: 1,
      broken: [{ source: '/', href, reason: 'Local target escapes dist' }],
    });
  });
}
