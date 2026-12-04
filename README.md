# Naren Srini — Research, design & AI product engineering

A static Astro portfolio built around Naren’s engineering practice: customer and domain discovery, exploratory research, product/UX design, engineering, evaluation, production and a maintainable handover. AstroPaper provides the publishing foundation; the active layouts and visual identity are custom.

## Review the three connected pages

- `/` — personal introduction, named Manulife product contributions, an interactive product lifecycle, technical practice and research entrance.
- `/about/` — canonical personal journey and full profile; `/story/` remains a compatible reading path through physical products, digital interfaces, smart infrastructure, industrial data and applied AI.
- `/research/safety-signals/` — a Responsible AI case study with reported evaluation scope, full supplied abstract, math rendering and an illustrative policy explorer.

The full experience, research, projects, community, credentials and original biography remain available. No original source detail has been replaced by the curated entrances.

## Development and production preview

Use a Node version meeting `package.json`’s engines requirement, plus pnpm. Keep `pnpm-lock.yaml`.

```sh
pnpm install
pnpm dev --host 127.0.0.1 --port 4324
```

For the production version, including full-text search:

```sh
pnpm build
pnpm preview --host 127.0.0.1 --port 4325
```

The preview is local, not the live GitHub Pages site. Astro may warn that the reserved posts/pages collections contain no Markdown files; this is intentional while original manuscripts have not been supplied.

If a corporate default registry requires credentials, use a command-scoped override for this personal project rather than changing global configuration:

```sh
pnpm install --registry=https://registry.npmjs.org
```

## Content and evidence

- `src/data/experience.json` — the full supplied LinkedIn Experience, with 13 roles, original metrics, dates and overlapping positions.
- `src/data/profile.json` — supplied biography, background, education, skills, languages, credentials, courses and recognition.
- `src/data/portfolio-archive.json` — approved publication abstracts/status, projects, community roles and verbatim visible recommendations.
- `src/data/product-practice.ts` — the user’s named Manulife products and full-lifecycle practice. Preserve the exact supplied product spelling until content review.
- `src/content/work/` — public work narratives with role-specific outcomes and source links.
- `docs/content-evidence.md` — the source-to-copy mapping and limits for the new narrative.
- `docs/portfolio-direction.md` — research on the aspirational reference and the adaptation strategy; subsequent user-supplied contribution details are recorded in PRODUCT.md and the evidence map.

Keep role-wide results and tools attached to the role that reported them; do not infer product-specific architecture or results. The Responsible AI entry remains a **Submission**, not an accepted paper. Its reported metrics concern Product A’s boundary-prompt population, not every product or prompt.

The explorer is an authored educational illustration: no live model, private thresholds, real customer prompts, backend, interaction requests or saved scenario data. Its rules do not reproduce the submission’s implementation or evaluation. The appearance preference alone is stored locally when storage is available.

No résumé, portrait, public email, internal diagram, private dataset or standalone technical manuscript has been fabricated. The recommendation marked Off and private credential identifiers are omitted. See `CONTENT_PROVENANCE.md`.

## Implementation

- `src/layouts/PortfolioLayout.astro` — shared metadata, navigation, system-aware appearance and footer.
- `src/styles/portfolio.css` — shared semantic palette, typography, controls and responsive layout.
- `src/styles/studio.css`, `story.css`, `research-case.css` — the three connected surfaces.
- `src/scripts/product-lifecycle.ts` — progressive-enhancement lifecycle selection, keyboard-operable with readable no-JavaScript content.
- `src/components/ResearchExplorer.astro`, `src/lib/research-policy.mjs` — educational policy UI and deterministic validated rules.
- `src/scripts/portfolio-search.ts` — Pagefind production search with local profile fallback, including the new story and products.
- `src/scripts/portfolio-theme.ts` — System/Light/Dark with explicit override and storage-failure handling.

Markdown/MDX, code highlighting and KaTeX are configured. Renderer fixtures stay in tests, not published demo articles.

## Verification

Browser tests use fresh Chrome contexts, not the user’s browser profile. With the existing isolated Hermes runtime and the production preview running:

```sh
PORTFOLIO_URL=http://127.0.0.1:4325 "$HOME/.hermes/tools/frontend-playwright/bin/python" -m unittest discover -s tests -p 'test_*.py' -v
node --test tests/*.test.mjs
python scripts/check_internal_links.py
pnpm lint
```

Coverage includes the three-page reading path, product anchors, all supplied archive details, research status/results, all four illustrative policy actions, keyboard controls, reset, no-JavaScript reading, search/fallback, appearance persistence/storage failure, reduced motion and responsive layouts. It is not a physical-device test or comprehensive accessibility audit.

To capture review evidence after a build:

```sh
PORTFOLIO_URL=http://127.0.0.1:4325 "$HOME/.hermes/tools/frontend-playwright/bin/python" scripts/capture_refresh.py
```

Captures and measurements are development artifacts under `.impeccable/review/`, not website content.

`public/social.png` is original browser-rendered typography from `scripts/render_social.py`, not generated photography. Its authored-origin provenance is embedded. If regenerating it, re-embed that origin with the available Impeccable asset tool before shipping. The active Figtree and JetBrains Mono fonts are self-hosted; retain their package license notices.

## Publication boundary

The user authorized publishing `redesign/zero-to-one` and opening a pull request into `main` for review. Approval to merge, change Pages settings or deploy is separate; the PR is not auto-merged.

`.github/workflows/portfolio.yml` validates pull requests with locked dependency installation, lint, Node regression tests, the complete Astro/Pagefind build and generated-link checks. Artifact upload and deployment are restricted to `main` push/manual runs, never PRs. Actions are pinned to verified commit SHAs; Node 26.14.0 and pnpm 12.15.0 match the tested environment.

Before merging the publishing PR, set **Settings → Pages → Build and deployment → Source → GitHub Actions**. The previously observed setting is legacy publishing from `main` at `/`, which does not build Astro. No Pages setting was changed while preparing the PR. After the approved merge, the workflow builds `dist` and deploys it to https://naren-srini.github.io/. A manual main-branch run is also available. This is a username site: do not add a project-site base path. The earlier `deployment/github-pages.yml` remains an inactive reference, not a second active workflow.

Original source history and the upstream template remain archived outside the shipped pages. AstroPaper’s MIT license remains in LICENSE, and the original portfolio license remains under `archive/legacy-site/`.
