# Visible research choices

## Scope and implementation

Both the homepage comparison and full safety-signals explorer now expose all four authored scenarios as labeled native radios inside `fieldset` / `legend` groups. The explorer also exposes both policy contexts. There is no select or hidden select backing state. Checked native dots and a full selected border complement the palette; keyboard focus outlines the whole label. Labels have a 44px minimum hit height. The grid wraps naturally: two columns on the ordinary phone, more where available, one column when enlarged text needs it. No forced word breaking, carousel, hover-only descriptions, custom keyboard handling, animation or network/storage behavior was added.

Home still starts at boundary / history 0 with Allow versus Safety Escalation. Explorer still starts/reset at routine / general / 0. Existing server-rendered outputs, enhancement-only controls, no-JavaScript explanations, polite status semantics, synthetic/paper boundaries and evaluator remain intact. Evidence paragraphs, authored bio, original records and source fixtures were not edited by this worker. This was an incumbent-identity refinement, not a redesign. Design direction was taken from the delegated brief; finish review was single-context, not independent review.

## Real RED → GREEN

Command (isolated installed Chrome / Python Playwright, source server only):

```sh
PORTFOLIO_URL=http://127.0.0.1:4326 \
  ~/.hermes/tools/frontend-playwright/bin/python -m unittest discover \
  -s tests -p test_visible_research_choices.py -v
```

Before implementation, the meaningful real-user flow failed on both routes: `Scenario` group radio count expected 4, actual 0. The test requires visible native controls and actual click/ArrowLeft decision updates, not a source-string match. After implementation that same flow passed. It also checks initial selection, selected state after click, both home context outputs, explorer policy selection and authored reset.

Additional coverage now exercises all 32 explorer scenario/context/history states through real radio/range actions, tests fail-safe handling when either selected input is removed by a browser-only corruption probe, and checks real browser default font preferences of 16/24/32px at 320/390/768/1440px. All pass. The original Node evaluator tests retain all 32 explicit decisions, malformed-input and immutable-default safeguards unchanged.

## Verification results

On `http://127.0.0.1:4326` only:

```sh
PORTFOLIO_URL=http://127.0.0.1:4326 PYTHONPATH=tests \
  ~/.hermes/tools/frontend-playwright/bin/python -m unittest \
  test_visible_research_choices test_research_feature test_refresh \
  test_reader_preferences test_research_case test_motion_polish -v
```

**29 tests passed**, including native keyboard selection/focus, initial contrast, no-JavaScript fallback, enlarged text, responsive reading, input/change motion deduplication, reset and no-network/storage comparison coverage.

`test_connected_pages`: **6 passed, 1 failed**. The unchanged `test_theme_controls_survive_unavailable_local_storage` reports a `Storage blocked` page error on the development server. The scenario/context no-network/storage test passes. The storage failure is outside the owned controls; its assertion was not weakened and shared theme code was not changed. Parent must confirm against the final production preview after its reserved build.

`node --test tests/*.test.mjs`: **50 passed**, including all evaluator/source/hosting/security checks. Scoped ESLint passed. `git diff --check` passed. Manual Impeccable detector reported advisories only for existing feature palette/type endpoints; no finding in the new shared choice stylesheet. No build, installation, Git write, push or deployment was run.

A migrated motion test initially used `.check()` while its synchronous observer intentionally reset the form, causing Playwright's post-check-state guard to reject the successful click. It now uses a real `.click()` and preserves every prior action/reset/animation/deduplication assertion; both motion modes pass. This was a harness correction, not an application behavior change.

## Responsive and visual evidence

Fresh captures cover both surfaces at **390, 768 and 1440px**, light and dark. Screenshot source images, feature crops and measurements live locally at:

`/Users/srinnar/.hermes/cache/scratch/visible-research-choices/`

`observations.json` records all 12 surface/theme/width cases: **0px document overflow** in every case. Ordinary-size label heights range from **45.75px to 89.25px**, all above the minimum. The new browser suite additionally verifies labels/word-breaking behavior and document width at 320px and enlarged text.

Representative crops inspected: `home-light-390.png`, `explorer-dark-390.png`, `home-dark-768.png`, `explorer-light-768.png`, `home-dark-1440.png`, `explorer-light-1440.png`. The two-column phone groups remain visible and readable; desktop/tablet controls wrap within their existing component columns. Native selected dots remain present in both themes. Full-document capture then coordinate crop avoids fixed-header artifacts from long element screenshots. No visual cleanup or hiding UI was used to stage evidence.

This is emulated Chromium layout/keyboard evidence, not physical touch-device, Safari or assistive-technology certification.

## Changed test files (parent integration inventory)

- `tests/test_visible_research_choices.py` — new real-user and 32-state/reflow coverage.
- `tests/test_research_feature.py` — radio actions, native arrow keys, whole-group geometry; all scope/safety/output assertions retained.
- `tests/test_research_case.py` — checked defaults and existing scenario-note association instead of obsolete select ID/value.
- `tests/test_refresh.py` — scenario/context radio actions only.
- `tests/test_connected_pages.py` — scenario/context radio actions only.
- `tests/test_reader_preferences.py` — radio actions and visible label type-size selector.
- `tests/test_motion_polish.py` — trusted radio click with synchronous observation, retaining input/change deduplication assertions.

No copy/story tests, fixtures, evaluator, shared layout CSS or parent-owned responsive tests were edited by this worker.

## Remaining integration work

Parent owns the final build/preview and complete release suite. Keep the development-server blocked-storage failure visible until that preview check. No known control-specific failures remain. Production preview 4325 was left frozen and untouched.

## Parent integration follow-up

The assembled source was subsequently built and tested on the production preview at port 4325. The unchanged blocked-localStorage regression passed there; no theme-code or test relaxation was needed. A 33-test focused production run passed, including this control suite, all 32 explorer states, enlarged text and the parent’s responsive/copy/record-preservation tests. The parent also resolved the independent reviewer’s narrow-comparison and shrinking-arrow findings, then passed a separate seven-step touch-emulated hiring-reader path. See `hiring-responsive-corrections.md` for precise scope and evidence. These are local browser checks, not publication or physical-device certification.
