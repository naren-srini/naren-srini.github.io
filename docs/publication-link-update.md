# Public preprint link update

The user supplied `arxiv.org/abs/2612.08332` for “From Safety Signals to Enterprise Actions: A Deployed Responsible AI Policy-Decision Layer and Guardrail Calibration Method”. The retrieved official abstract page matched the full title and displayed arXiv:2612.08332v1, submitted 4 Dec 2026.

Canonical public reading URL: https://arxiv.org/abs/2612.08332 . This intentionally retains the user's unversioned record link. No arXiv posting is interpreted as conference acceptance.

Changes: the first publication's existing `url` field now holds that URL; the Research index automatically exposes Read publication; Home's research feature and the research case expose Read preprint on arXiv; the explorer's Research details link prefers the public URL and retains the profile fallback. The obsolete statement that no full paper is linked was corrected. Existing abstracts, metrics, contributors, original venue-submission date, Submission status, other publication links and record provenance remain unchanged. The verified arXiv record contains a fuller author list than the original partial collaborator list; no author metadata rewrite was requested or performed.

Verification: recorded failing tests for the formerly absent link and remaining profile-only destinations, then passing tests after changes. Production build, Astro check, TypeScript and ESLint passed. All 27 targeted browser regressions passed, including three new publication-link tests. Local link validator checked 19 pages / 88 distinct local targets with no broken targets. Manually inspected Home research actions at 1440px and 390px; no document overflow. Evidence: `.impeccable/review/publication-link/`.

Preview: http://127.0.0.1:4325/research/ . No commit, push or publication.
