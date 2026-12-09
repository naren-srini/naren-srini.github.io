# Hiring-reader responsive corrections

## Scope

Preserve the authored portfolio and approved bio. Remove redundant reading commentary, make research choices directly visible, and repair the measured relationships between project illustrations, titles and action icons. The preceding local release candidate is not the final publication target.

## Parent-owned corrections

- Address the independent mock-reviewer findings too: the decision comparison now changes from columns to a readable stack when its own container is narrower than 28rem. The desktop branch connector is omitted in that stacked presentation. Real text-Range checks prove complete action words at 16/24/32px browser defaults.
- Keep the research-jump arrow at 20×20px and align it with the first text line when the label wraps; use a constrained grid and line-height-relative alignment instead of a shrinking flex item.

- Equalize the two secondary project columns and remove VOICE Bot’s explicit 48px top offset. Preserve the featured project’s separate image/copy hierarchy.
- Remove the featured SVG’s tablet-only 280px height cap. Its viewport now follows the intrinsic 560:310 aspect ratio rather than introducing letterboxing as the column grows.
- Set delivery-link arrows to 18×18px instead of 18×20px; keep their no-shrink behavior.
- Remove “More about my work:” above actual product evidence links. The links remain.
- Remove the credential introduction explaining that visible completion/expiry dates are shown below, including its redundant generic profile link. Individual credential verification links and every record remain.
- Migrate only the authorized removed-link counts for About, Story and Credentials. No hidden replacement links were added.

## Regression evidence

The three initial geometry tests failed on the original source: unequal/staggered project figures and titles, capped SVG viewports at intermediate widths, and non-square delivery arrows. All three pass after the bounded CSS corrections.

The metadata-copy test first failed on the Credentials route and all three product routes. It passes after the exact redundant paragraphs are removed. Existing factual/quotation/abstract invariants and all remaining profile/author/credential links pass.

`tests/test_responsive_composition.py` also checks every canonical route plus the 404 page in both themes at 320, 360, 390, 480, 600, 700, 701, 768, 850, 1024, 1280, 1440 and 1920px: **494 layout states across 19 routes**. It checks document overflow and actual heading/media/project bounds, not document width alone. The test writes per-state JSONL when `RESPONSIVE_EVIDENCE_DIR` is supplied.

Source/dev verification at `http://127.0.0.1:4326`: **9 tests passed** across responsive composition, editorial copy and protected editorial quality. Evidence: `/Users/srinnar/.hermes/cache/scratch/hiring-responsive-dev/route-layouts.jsonl`.

A development hot reload briefly replaced a document during an immediate icon count; the prerequisite now positively awaits a nonempty icon collection before measuring it. Geometry tolerances and missing-content rejection remain intact. The copy harness also closes HTTP responses, including expected 404 responses.

## Remaining integration gates

These source/dev checks are not a production release or physical-device certification. Final integration must rebuild the site after all workers finish, exercise the visible research choices and mock-user reading paths against the production preview, inspect representative captures, and review the exact final diff. The earlier full suite covered the previous build (183 tests, one strict wheel-frame scheduling failure); it is not fresh validation of this refinement, and its strict assertion was not weakened.

A diagnostic subclass reran the unchanged strict test and captured its real browser samples without altering any assertion. The frozen local preview produced a maximum frame gap of 85.2ms; the unchanged public site also failed the same 50ms threshold, with a maximum gap of 79.8ms. Both received a trusted/cancelled 600px wheel event and moved from scrollY 1000 to 1600. This supports separating the shared timing failure from the new content/layout changes; it does not certify smoothness or establish its ultimate cause. Raw samples are retained in scratch `wheel-local-baseline.json` and `wheel-public-baseline.json`.

## Assembled production-preview validation

The parent subsequently rebuilt all 19 routes and the Pagefind index on port 4325. Astro checked 98 files with zero errors, warnings or hints; standalone TypeScript, ESLint, all 50 Node tests and all 88 distinct generated local-link targets passed. The current advisory scan reported no advisories.

A focused production run passed **33 browser/content tests**, including all six composition regressions, the 494-state route matrix, native radio/keyboard/reset behavior, all 32 explorer states, enlarged text, complete profile/career records, exact approved bio, no-JavaScript reading, remaining source links and factual/quotation/abstract integrity. The development-only blocked-storage error did not reproduce: the unchanged production-preview storage-failure test passed.

A separate seven-step touch-emulated hiring-reader path passed: identify Naren and his positioning, compare visible scenarios, read About and expand the actual profile, inspect/dismiss a product, read/change/reset the research explorer, find Experience and reach the approved Contact action. It generated no page errors and submitted nothing externally. Five final phone/tablet/desktop captures were inspected, including the stacked comparison at a real 24px browser default. The report is `/Users/srinnar/.hermes/cache/scratch/hiring-final-qa/report.json`; final matrix rows are in `/Users/srinnar/.hermes/cache/scratch/hiring-responsive-production/route-layouts.jsonl`.

## Final regression and preservation follow-up

The complete run exercised **197 tests**. It exposed two obsolete presentation contracts (eight subcases still demanded staggered/unequal project columns, and eight still demanded side-by-side phone decisions), plus the previously reproduced strict wheel-frame scheduling failure. The presentation assertions now require the user-requested equal/baseline-aligned secondary projects and readable stacked phone decisions. Immediate first feedback, both outcomes within the phone viewport, native behavior, content, focus, zero page-scroll change and overflow assertions remain enforced; the scrolling-frame threshold was not changed.

Independent code review also caught a real formatter regression: the credential template had lost each `Issued` paragraph while its JSON remained intact. A separate fix restored it and strengthened the credential test to match every article to its exact source record, including issued date, status, displayed issuer, expiration and verification URL. The strengthened test first failed on all 20 dates, then passed after restoration. No raw data changed. Do not treat a page-wide date occurrence as record preservation.

After the one-paragraph restoration, the production build, TypeScript and lint were rerun successfully. **19 post-fix production tests passed**: the stronger credential regression, all six composition checks (including all 494 layouts), the complete research-feature suite and all visual-project tests. This is a combined full-run plus targeted-retest record, not a claim that one fresh full run returned all green. The only unresolved baseline failure is the unchanged strict scrolling-frame timing check, which also reproduces on the public baseline. Publication is not established by these local checks.
