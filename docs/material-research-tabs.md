# Material-inspired research segments

## Component contract

The user rejected the outlined radio-tile appearance. Replace it with one shaded segmented rail, a filled active surface, quiet inactive labels and restrained state feedback. Preserve the portfolio’s Figtree, cobalt/navy/cool-white palette and 6px control corners; the rail’s local 8px radius groups the 6px segments. This is a bounded component skin on Home and the full research explorer, not a new portfolio world.

The native inputs remain the single source of selection, keyboard behavior and form reset. Their normal-display circles are transparent over the full label hit area; the visible label supplies the segment. This is a single-choice parameter control, not navigation between tab panels, so it deliberately retains radio-group semantics rather than introducing a misleading ARIA tablist or duplicate hidden backing state. No application JavaScript, values, evidence, data or dependencies changed.

## Design and states

- Tonal grouped rail, transparent inactive segments and contrasting filled/elevated selection; no normal-display radio circles or outlined cards.
- Equal-height rows with 1/2/4-column container-driven layouts, never a three-plus-one orphan row. Relative thresholds accommodate larger browser text.
- 180ms background/text/elevation transitions with stable hit geometry and immediate policy updates. Reduced motion removes transitions.
- At least 44px labels, whole-label pointer/touch targets, native arrows and visible focus.
- Forced colors restores native/system-color affordances, including selected hover. This accessibility exception preserves state when custom shading is suppressed.

## Verification

Observed meaningful RED then GREEN for the new painted design, balanced wrapping and forced-color fallback. The generated-transition check also failed against the frozen preceding build (no transition) and passes on the new implementation. An additional forced-colors hover test caught an inherited-specificity collision; the final scoped rule preserves Highlight/HighlightText while hovered.

Production build checked 98 Astro files with zero errors/warnings/hints and generated all 19 routes. TypeScript, lint, all 50 Node tests and all 88 distinct local link targets passed. A 30-test focused production-preview run passed: the five new material-control checks, all 32 explorer states, missing-selection fail-safe, actual clicks/arrows/reset, 16/24/32px browser defaults, both themes, all 494 responsive route states and existing motion/deduplication behavior. The final forced-colors hover adjustment was verified on source/dev; it does not change ordinary-display capture pixels.

Four real production-preview selector captures were inspected at 390/768/1440px in both themes. They show exposed labels, a clear active segment, no visible normal-display circles and no orphaned row or clipped text. Evidence: `/Users/srinnar/.hermes/cache/scratch/material-research-tabs/captures.json` and the four referenced PNGs. The unchanged seven-step touch-emulated hiring-reader path also passed with zero page errors: `/Users/srinnar/.hermes/cache/scratch/material-tabs-reader-flow/report.json`.

The manual detector’s only choice-stylesheet finding was the local 8px rail radius, an intentional component-level adaptation for the requested Material-inspired grouping. No global DESIGN.md/sidecar repair is part of this task.

## Final local validation

The complete frozen-preview run exercised **202 tests**. All selector-specific tests passed. Two other assertions failed: the existing 50ms wheel-frame scheduling threshold, and the unchanged Handover keyboard-index assertion. Handover passed immediately on an unchanged isolated rerun and again in the final post-rebuild cohort; no navigation implementation or test threshold was changed. Do not describe that full run as all green.

The final forced-colors selected-hover cascade was then rebuilt into the production preview. Build, standalone TypeScript and lint passed again, followed by **17 passing production-preview tests**: all five Material controls checks (including system-color hover), all 32 explorer states, enlarged text, all six composition regressions/all 494 layouts, and the complete product-home module. This is a full-run plus targeted-retest record, not a second complete run.

Independent finish/source review returned **ship**, with no material fixes. It reviewed the four actual captures, both stylesheets, complete new tests, hit-target/focus/contrast/motion/forced-colors behavior and the intentional 8px rail radius. Its verdict is `/Users/srinnar/.hermes/cache/scratch/material-research-tabs/finish-review.md`.

The public baseline remains `8da47dd`; this component iteration is local until approved. No application HTML, JavaScript, values, evidence, data or dependencies changed.
