# Naren Srini — Research → Systems

Local rebuild of https://naren-srini.github.io, based on AstroPaper v7.2.1 (217c4e3362aa481951a6e1cc8ebde4a468f1074c). Custom editorial layouts; no framework UI or browser credentials are shared with this repository.

## Development

Use Node 24 LTS or a compatible recent Node (minimum in package.json) and pnpm.

```sh
pnpm install
pnpm dev --host 127.0.0.1 --port 4321
pnpm run build
pnpm preview --host 127.0.0.1 --port 4322
```

If your default registry needs corporate credentials, for this personal project only:

```sh
pnpm install --registry=https://registry.npmjs.org
```

This does not change global registry configuration. Keep pnpm-lock.yaml. Search uses local profile matching in development and as a network-failure fallback; the production build generates the Pagefind full-text index for all published profile sections.

## Content

- `src/content/work/`: detailed public work narratives with role-specific outcomes and source links.
- `src/data/experience.json`: complete 13-role career history, including original metric context and overlapping positions.
- `src/data/portfolio-archive.json`: publications, projects, volunteering and displayed recommendations; preserves source wording and submission status.
- `src/data/profile.json`: supplied biography, education, top skills, languages, causes, credentials, courses and recognition.
- `/research/`, `/experience/`, `/projects/`, `/community/`, `/credentials/`: dedicated content archives, with native disclosures for longer source material.
- `src/data/work.ts`: curated homepage/index metadata; keep titles and slugs aligned with the Markdown work collection.
- `src/pages/about.astro`: public biography and context.
- `src/content/posts/`: reserved for original technical writing. No generated articles have been published; add routes when writing is supplied.
- `src/layouts/PortfolioLayout.astro`: metadata, navigation and shared layout.
- `src/styles/portfolio.css`: actual visual tokens and responsive styles.
- `src/scripts/portfolio-theme.ts`: System/Light/Dark with storage fallback and explicit override.
- `src/scripts/practice-focus.ts`: keyboard-accessible focus figure; not an internal product architecture.
- `src/scripts/portfolio-search.ts`: static full-text search and fallback.

Markdown/MDX, code highlighting and KaTeX are configured. The renderer test is local-only; the supplied Responsible AI abstract uses build-time KaTeX for its reported values without publishing an invented demo article.

## Testing

Browser tests use Python Playwright with a fresh Chrome context, not the user's profile. Install Playwright in a dedicated Python environment, with Chrome installed, or use the existing Hermes isolated runtime:

```sh
/Users/srinnar/.hermes/tools/frontend-playwright/bin/python tests/test_portfolio.py
PORTFOLIO_URL=http://127.0.0.1:4322 /Users/srinnar/.hermes/tools/frontend-playwright/bin/python tests/test_portfolio.py
PORTFOLIO_URL=http://127.0.0.1:4322 /Users/srinnar/.hermes/tools/frontend-playwright/bin/python tests/test_profile_content.py
node --test tests/markdown.test.mjs
```

The suite checks current identity, real work routes and public sources, theme preference/override, keyboard focus interaction, search, missing-route recovery, no-JavaScript core content, reduced motion and overflow at multiple widths. It is not a complete accessibility audit.

## Preserved originals and publication boundaries

Original commit: 3705689c5925f2fb1813dc52380b7b0a2e42b80d. Original source is retained on local `archive/pre-ai-rebuild` and under `archive/legacy-site/`; archive files are excluded from Astro checks and the static output. Upstream template pages/content/layouts are retained under `archive/upstream-template/`, also not published.

The user supplied the full LinkedIn biography, roles, projects, publications and recommendations and approved existing figures with context and source links. No internal traces, proprietary diagrams, customer data or generated technical articles are included. The Off recommendation and private credential identifiers are omitted. Source and asset provenance: `CONTENT_PROVENANCE.md`.

## Deployment — approval required

Branch publication is approved for GitHub review. Deployment and merging into main are not approved. Work is on `rebuild/ai-portfolio`. Keep production at https://naren-srini.github.io/ and do not add a project-site base path. After review, create a PR to the personal repository, configure Pages to GitHub Actions, and use the official Astro static-deployment workflow. A manual-only workflow template is under `deployment/github-pages.yml`; move it into `.github/workflows/` only when deploying is approved. Do not publish archive files as a branch-based website.

## License

AstroPaper's MIT license is retained in LICENSE. The original portfolio license remains in archive/legacy-site/LICENSE.md. Fonts retain their package license notices.
