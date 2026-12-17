# Fresh portfolio acceptance contract

This contract replaces all previous tests, check scripts, failure ledgers and release gates by explicit user instruction. Archived results are history, not current acceptance criteria or passing evidence.

## Scope and facts

- Target: Research Gallery, `naren-srini/naren-srini.github.io`, main. No Studio Index candidate changes.
- Preserve the original public profile, experience and archive records against the published-source fixture (the fixture records its commit). Preserve the separately approved biography verbatim and the approved Education introduction.
- Senior AI Research Engineer remains the formal title. AAAI 2027 remains a submission. Advisor work is a team contribution. Preserve “Group Benefits Knowedgebot”. Do not attach role-wide tools, private architecture, customer data or invented outcome figures to products.

## Structure and behavior

- Home leads with the research-to-production thesis, not a product. “Get to know me” reaches `#about-me`. No product previews or play-illustration controls on Home. Real graphics animate automatically once; reduced-motion and no-JavaScript users see static graphics and readable content.
- The wordmark is the only Home link. Primary navigation is Work, Research, Experience, About, Connect. Mobile menu opens, closes and permits real navigation. Keyboard skip navigation and focus indicators work.
- Work has exactly three equal selected exhibits. Each exhibit's heading is its sole product-page link. Quick view is a button enhanced only with JavaScript/native dialog support. Each modal is named, modal, keyboard-contained, closable, restores focus and scroll, and links to the full product page. Full pages lead with contributions.
- Research has one shared case invitation. Publication statuses, source links and original abstracts remain intact. The synthetic policy explorer is explicitly an illustration, not employer policy; test its input validation and actual control/output behavior.
- About retains the approved biography, Education, skills, languages and the native seven-stage delivery disclosure. The original-profile disclosure is absent.
- Connect offers LinkedIn and GitHub only; no fake form, personal email, resume or availability claims.
- Search returns real Pagefind results, treats hostile queries as text, and offers browsing without JavaScript. Browser Back/Forward and 404 recovery work.

## Rendering and accessibility signals

- Enumerate every built HTML document and internal asset/link/fragment. Reject missing targets, unsafe URL schemes, duplicate IDs and broken metadata; follow explicit alias redirects before checking fragments.
- Exercise core pages at 320, 390, 768, 1440 and 1920 pixels in both system themes. Reject horizontal overflow, missing H1/content, browser exceptions and failed same-origin resources.
- Check actual visible HTML text against its composited solid background: at least 4.5:1 normally, 3:1 for WCAG large text. Check keyboard focus and native controls. These are automated accessibility signals, not a claim of WCAG conformance or a physical-device audit.
- Check hover and focus text contrast on real controls. Motion tests require generated animation/progress and reduced-motion cancellation; absence of errors is not motion verification. Negative browser mutations must prove the overflow, contrast, modality and automatic-art assertions reject broken states.

## New release gates

1. Locked dependencies, lint, TypeScript and production build including Pagefind.
2. Fresh Node policy/security tests, Python source/fact/link validators and browser acceptance tests; no skipped tests.
3. Calibration cases for the validators and browser guard failures; source-bound JSON result with executed IDs, route/viewport counts and screenshots.
4. Dependency audit, scoped diff integrity, and independent whole-candidate/editorial/visual review. A local browser pass is not independent review.
5. Pages deployment depends on successful new automated gates; live verification follows deployment. CI success is only claimed after a real remote run. This reset itself neither commits nor publishes.

## Independent approval format

The automated entry point is `pnpm quality`. It builds first, runs source/security/link/browser/audit checks without skips, owns a separate static-build loopback server, and writes a fresh timestamped evidence directory; `artifacts/latest.json` points to its report. Every Python test's outcome is written to JSONL and compared against the discovered/unique completed IDs, not just the process exit code. Selected flows and any failures retain Playwright traces.

Motion acceptance covers automatic activation, positive initialized-clock progress within 250ms, and reduced-motion cancellation; it does not claim frame continuity or smoothness. Frozen-clock, disabled-animation, nonmodal-dialog, broken-link, contrast/overflow and release-configuration mutations must be rejected.

A trusted maintainer records the independent review in `.release-review.json`. Use this schema only after reviewing the exact candidate; do not turn the illustrative template into fake passing evidence:

```json
{
  "schema": 1,
  "approved": false,
  "candidate_sha256": "<exact fingerprint from the acceptance report>",
  "reviewer": "<named independent reviewer>",
  "reviewed": ["source", "editorial", "visual", "test-quality"],
  "open_blockers": []
}
```

Missing approval deliberately blocks the main-branch review job and deployment. The validator is an explicit source-bound maintainer attestation gate, not cryptographic identity authentication. Source, assets, tests, scripts, workflow, current documentation and design surfaces are fingerprinted; generated evidence and Pagefind copies are not. A code change requires a fresh review.

The workflow uses JSON (valid YAML) so the fresh CI tests can parse the exact configuration with the standard library. GitHub ref/SHA expressions appear only in concurrency/artifact metadata; trusted runner paths are passed via environment. No untrusted issue, PR or commit-message expression is interpolated into a shell command.

## Limits

External source URLs are checked for identity, not authenticated availability. Screenshots must be inspected before claiming visual review. Do not reuse historical test totals or outstanding-failure counts. Future defects discovered by this fresh suite are new findings, not migrated old ledger entries.
