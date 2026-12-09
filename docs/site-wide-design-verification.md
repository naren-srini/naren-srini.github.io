# Site-wide consistency — local verification

## Result

The modern-language refinement is implemented locally across the shared portfolio system, with all **19 routes reviewed**. The independent visual finish verdict is **`ship`** for the supplied captures and scoped artifact; the independent code review passed with no security concerns, logic errors or suggestions. This is not publication authorization or a claim that the full local test run was entirely green.

## Executed checks

| Check | Actual result |
|---|---|
| ESLint | Passed |
| Astro diagnostics | 98 files; 0 errors, 0 warnings, 0 hints |
| Production static build + Pagefind | Passed; 19 HTML pages, 16 search-indexed pages |
| Standalone TypeScript | Passed |
| Node regression suite | 50 tests; 50 passed; 0 failed |
| Generated internal links | 19 HTML pages, 88 distinct local targets; no broken targets |
| Audit inventory reconciliation | 19 unique routes; no missing or duplicate routes |
| Fresh candidate route sweep | 38 desktop-light/phone-dark rendered states across all 19 routes; one main H1, Figtree body, six expected navigation labels, no document overflow or page errors |
| Full browser/content discovery run | 212 tests in 757.284s; 1 strict timing failure and 1 opt-in production-search skip; remaining tests passed |
| Explicit candidate production Search gate | All 4 tests passed in 25.737s with `SEARCH_REQUIRE_PAGEFIND=1`; resolves the opt-in skip above |
| Independent code review | Passed; complete 20-file tracked patch plus three new test modules and feature documentation reviewed |
| Independent visual finish review | `disposition: ship`; all eight supplied desktop/phone/state captures valid and inspected |
| Documentation review | Shared roles confirmed; a bounded heading-taxonomy wording correction was applied |

The build still emits the existing empty `src/content/pages` / `src/content/posts` collection notices. No placeholder posts or invented writing were added to suppress them.

The full regression run includes the existing responsive-composition, reader-preference, native navigation/history, disclosure, modal, research-policy, protected-content and credential-record checks. Its sole failed assertion is detailed below; no existing test or fixture was weakened.

## Strict motion-check limitation

`tests/test_reference_ux.py:142`, `test_eligible_desktop_wheel_has_bounded_interpolation`, requires every sampled frame interval during motion and settlement to remain at or below **50ms**. It failed that continuity assertion in the full local run.

An isolated rerun against the candidate failed the same assertion (3.468s). The exact unchanged test against **https://naren-srini.github.io/** also failed the same assertion (4.553s). Both commands returned failure. The scrolling implementation and this strict test are unchanged by this design candidate. The comparison establishes a failure shared with the published baseline in this local test environment; it does not establish a newly introduced design regression or prove a specific host/runtime cause.

No tolerance, deadline, sampling assertion or production motion duration was changed to obtain a pass. The local suite is **not all green**. A clean candidate CI result has not been obtained because this refinement has not been pushed or published.

## Candidate Search verification

```sh
PORTFOLIO_URL=http://127.0.0.1:4325 SEARCH_REQUIRE_PAGEFIND=1 PYTHONDONTWRITEBYTECODE=1 /Users/srinnar/.hermes/tools/frontend-playwright/bin/python tests/test_search_recovery.py -v
```

All four tests passed against the rebuilt candidate, not the former frozen preview. Actual Pagefind module, worker, metadata, WASM, index and fragments returned HTTP 200; `observability` produced **7 full-text results**, without the development/profile fallback. Search remained one line with zero horizontal overflow at widths 1440/390/768 and genuine Chrome default fonts 16/24/32. Keyboard recovery/results, empty reset, loading cleanup, overlapping submissions and markup-like input checks passed.

A separate real-keyboard capture confirmed the recovery anchor has a visible 2px cobalt outline with 5px offset. Native product modality, the 15px/550/6px/48px primary Close button, Escape dismissal and trigger-focus return were also exercised successfully.

## Preservation and scope

Protected `profile.json`, `experience.json` and `portfolio-archive.json` are unchanged. Dependency manifests, lockfile, deployment workflow, scroll controller and strict reference test are outside this refinement’s edits. The exact approved bio, publication submission status, original abstracts/quotations, issue/expiry dates and research population/metric qualifications remain protected by the existing checks.

Verification used installed Chrome 158 and responsive/default-font emulation. It is not physical-device testing, a Safari/Firefox matrix, field performance measurement or comprehensive accessibility certification. Top-view and targeted-state screenshots are not full-page visual captures of every pixel.

## Evidence and delivery

Task-local evidence: `~/.hermes/cache/scratch/site-consistency/`:
- `verified-audit-inventory.json`, `primary-audit.json`, `archive-product-audit.json`
- `candidate/summary.json`, `candidate/routes.jsonl`, `candidate/interaction-captures.json`, eight review captures
- `candidate.patch`, `code-review.json`, `finish-review.md`, `documentation-review.md`
- `reading-layout-fix-report.md`; Search worker report at `~/.hermes/cache/scratch/search-recovery-report.md`

Full-suite tracked terminal result: `proc_6047b7f96d4a`.

Local review: **http://127.0.0.1:4325/**. At this validation point no commit, push, publication or GitHub setting change had been performed for the refinement. The user subsequently authorized publication of all completed work. Production completion requires separate exact CI, deployment, artifact and live-behavior evidence; this local report does not claim that completion.
