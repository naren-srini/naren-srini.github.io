# Naren Srini — Research Gallery

Static Astro portfolio with native navigation, original SVG/CSS graphics, self-hosted fonts, progressive enhancement and Pagefind search. AstroPaper supplies the publishing foundation; the gallery identity and content architecture are custom.

## Pages

- `/`: the research-to-production thesis, automatic graphics, approved biography, career highlights and a qualified research invitation. Product exhibits belong to Work, not Home.
- `/work/`: three selected product contributions, native quick views and ordinary full-page links.
- `/research/` and `/research/safety-signals/`: original publication records and an explicitly illustrative policy explorer.
- `/experience/`, `/about/`, `/connect/`: the full chronology, approved biography/education/delivery practice, and the supplied LinkedIn/GitHub channels.
- Projects, Community and Credentials retain public archive records. Search provides indexed discovery and a static browsing directory. Contact redirects to Connect; Story remains an About-canonical legacy reading route.

## Development

Use Node meeting `package.json`'s engines requirement and the declared pnpm version. Retain the lockfile and font license notices.

```sh
pnpm install --frozen-lockfile --ignore-scripts
pnpm dev --host 127.0.0.1 --port 4324
```

For a production preview with search:

```sh
pnpm build
pnpm preview --host 127.0.0.1 --port 4325
```

An empty reserved posts/pages collection produces expected Astro content-loader notices. The preview is local, not the live Pages site. If the default corporate registry requires credentials, use a command-scoped public-registry override rather than changing global configuration.

## Facts and disclosure

`src/data/profile.json`, `experience.json`, `portfolio-archive.json` and `product-practice.ts` own supplied facts. `src/lib/editorial.ts` owns the user-approved biography. Preserve the original publication statuses and abstracts, attribution, source URLs and “Group Benefits Knowedgebot”. The AAAI entry is a submission, not an accepted paper; Advisor work is a team contribution. Do not assign role-wide tools/results to individual products or invent confidential architecture, customer data, a résumé, personal email or availability claims. See `CONTENT_PROVENANCE.md` and `PRODUCT.md`.

## Fresh QA

`QUALITY.md` is the only current acceptance contract. Previous tests, check scripts, outstanding-failure ledgers, QA receipts and the old workflow were archived outside the repository. Their passing totals and outstanding counts are not current evidence.

With an isolated Python environment containing Playwright 1.65.3 and Chrome installed:

```sh
PORTFOLIO_PYTHON="$HOME/.hermes/tools/frontend-playwright/bin/python" pnpm quality
```

The runner performs lint, standalone TypeScript, Astro/Pagefind build, fresh Node security/policy tests, every generated internal link/asset/fragment, the complete fresh Python suite and dependency audit. It uses an owned Python loopback server for the real `dist/` files and 404 document, and stops only that server; an existing Astro preview is untouched. No test skip, missing count or mid-run source mutation is accepted. Reports, per-test outcomes, screenshots and selected traces go to ignored `artifacts/` and are uploaded by CI.

For focused checks against an existing production preview:

```sh
node --test tests/*.test.mjs
python3 scripts/validate_site.py
PORTFOLIO_URL=http://127.0.0.1:4325 "$HOME/.hermes/tools/frontend-playwright/bin/python" -m unittest discover -s tests -p 'test_*.py' -v
```

Browser tests use isolated contexts, never the user's profile. Coverage is automated behavior, responsive geometry and solid-background text contrast, not a physical-device, screen-reader or comprehensive WCAG audit. Negative mutations prove key validators reject broken states.

## Release approval and CI

```sh
python3 scripts/review_gate.py
```

This separate gate intentionally fails until a trusted maintainer supplies `.release-review.json` following an independent whole-candidate source, editorial, visual and test-quality review. See `QUALITY.md` for the approval schema and limitations. Approval is bound to the current source fingerprint; missing, narrow, stale or blocked reviews cannot authorize release. Never create a fake approval to turn the gate green.

`.github/workflows/portfolio.yml` runs the fresh automated gates on PRs and main. Pages deployment is main-only and depends on **both** automated acceptance and independent review. The workflow is JSON syntax, which is valid YAML and can be parsed exactly with the standard library. Actions are SHA-pinned; builds use Node 26.14.0 and pnpm 12.15.0. A local pass does not establish remote CI success, publication or live correctness.

This QA reset does not itself commit, push, deploy or change hosting settings. Retain AstroPaper's MIT LICENSE and the original license under `archive/legacy-site/`.
