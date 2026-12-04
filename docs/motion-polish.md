# Portfolio motion thesis

## Scope

User feedback: make page changes, clicked links and in-page interactions feel smoother and more polished for a hiring leader reading the portfolio. Preserve the existing visual identity, evidence, reading paths, reader-preference improvements and native browser behavior. Local implementation/testing only; no publication is authorized by this feedback.

## Observed baseline

- Cross-document fades and native smooth anchor scrolling already exist, with a reduced-motion path.
- A real Chrome footer-to-Contact navigation captures the entire long `main` as a named transition. Its generated group animation changes transform from `matrix(1, 0, 0, 1, 72, -3681)` to `matrix(1, 0, 0, 1, 72, 77)` and height from `4408.62px` to `642.859px` over 180ms. This is a document morph, not merely a quiet fade. Evidence: `/Users/srinnar/.hermes/cache/scratch/naren-motion-audit/before-native-navigation.json`.
- Product quick views and semantic lifecycle/result replacements currently change immediately.
- The pinned Impeccable motion-capture command fails on full-document navigation with `Cannot read properties of undefined (reading 'ready')`. Its output is not treated as a successful recording. Browser-level compositor recordings are required instead.

## Motion thesis

- **Focal continuity:** turning to another page in the same research letter. The masthead remains a steady frame; the reading viewport changes without morphing a many-screen document or moving the reader thousands of pixels.
- **Continuity:** complementary, short viewport cross-fades for native page navigations; retain browser-controlled anchor scrolling and history restoration. Product previews enter/leave as shallow, native overlays.
- **Feedback:** short color transitions acknowledge actionable links and selected controls. A small, interruptible settle marks semantic lifecycle/research-result changes after their content and accessible state have updated, never delaying information or replaying on initial render/no-op actions.
- **Budget:** compositor-friendly opacity/transform, no new animation library, no route interception, no automatic section reveals, no scroll hijacking, no artificial loading delay. Routine feedback stays below 300ms. No full-document geometry interpolation.

## Accessibility and fallbacks

Keep ordinary links, modified/new-tab clicks, no-JavaScript reading, native dialog cancellation, focus return and scroll restoration. Reduced motion removes spatial travel/page choreography while preserving immediate state and quiet non-spatial feedback. Unsupported cross-document transitions fall back to ordinary navigation; do not install a client router just to simulate them.

## Verification plan

Test actual native `pagereveal` transitions, viewport/header geometry, long-page footer links, repeated/history navigation, native anchors and widget initialization. Check desktop/phone, both themes, keyboard, normal/reduced motion and rapid interruption. Record actual painted normal/reduced frames—not just the new DOM beneath transition snapshots—and preserve tool limitations. Re-run the complete production suite and perform independent code/motion review before calling the pass finished.
