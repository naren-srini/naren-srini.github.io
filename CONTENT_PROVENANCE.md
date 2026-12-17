# Content and asset provenance

## Public content

- User-approved display name: Naren Srini; full professional name: Narayanan Srinivasan.
- Current role, engineering themes and recent public contribution context: https://www.linkedin.com/in/snarayanan-dev/ and https://www.linkedin.com/in/snarayanan-dev/details/experience/, reviewed through an authenticated read-only browser session. Credentials and unrelated account content are not stored here.
- Full biography, education, grades, language proficiency, top skills and causes were supplied directly by the user. Source data is structured in `src/data/profile.json`.
- The user explicitly approved including LinkedIn figures with their original context and source links. Experience data preserves 13 roles and overlapping employment; role dates and source-reported duration strings are preserved, not recomputed.
- `src/data/portfolio-archive.json` preserves 3 publication entries, 10 projects, 6 volunteer roles and the 8 recommendations marked On in the user's paste. Quotes and project/publication descriptions are retained, not replaced with generated articles. The recommendation marked Off is excluded.
- The AAAI 2027 entry remains Submission, without an acceptance claim or invented PDF/code link. The approved archive now includes the arXiv preprint link https://arxiv.org/abs/2612.08332, not evidence of acceptance. Its reported evaluation population and methodology accompany the results. Earlier publication URLs and available project reports come from the public profile.
- The credentials page combines 10 authenticated and 10 public profile entries, deduplicated by title, retaining issued/expired dates without private credential IDs. Fifteen courses and one award come from the public profile.
- No new standalone technical blog posts have been invented.
- The user subsequently supplied a detailed full-product lifecycle narrative and named Manulife products. Their descriptions are personal contribution statements, not product-specific LinkedIn metrics or independently verified architectures. Exact user spelling is retained for Group Benefits Knowedgebot pending review. docs/content-evidence.md records each new narrative source and its limits.

## Assets

- public/mark.svg: original cobalt/white vector mark authored for Naren Srini, built from a simple N monogram. No third-party artwork.
- public/social.png: browser-rendered typography composed by scripts/render_social.py, using the site's real name and positioning with self-hosted Figtree. Not a generated photograph or a benchmark figure. Authored-origin provenance is embedded in the PNG.
- Homepage lifecycle exploration: text and controls based on the user's stated working practice, not an internal product architecture or a claim that projects follow a rigid waterfall.
- ResearchExplorer: authored synthetic educational policy rules; no live model, private thresholds, network calls or saved scenario data. The research abstract motivates the question but the illustration does not reproduce its implementation or evaluation.
- Figtree and JetBrains Mono: self-hosted Fontsource package fonts in the active layout; retain upstream OFL/license notices. Earlier typefaces may remain as unused project dependencies, not active design tokens.
- Archived imagery and resume belong to the original portfolio and are not published in this rebuild.

## Publishing rule

Do not add internal datasets, diagrams, prompts, traces, customer details, new performance claims or employer assets without explicit publication approval. Separate personal contribution from team outcomes. No generated research articles or fictional publications.
