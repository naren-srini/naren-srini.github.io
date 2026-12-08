# Motion continuity — preview iteration

## Scope

User feedback: page-to-page and in-page transitions do not feel modern, fluent or professional. Improve the hiring-leader reading experience without redesigning the identity, changing approved content, adding a client router, hiding sections until scripts run, or replacing native navigation/history/focus.

The user approved an isolated preview branch and CI, not publication. Main and the live Pages site must remain unchanged during this iteration. Baseline: published commit `1209bcaa65deaa7c359c98df85c1cfcb6355a5ff`.

## Observed, not assumed

A fresh Chrome 158.0.8127.108 headless context visited the public site at a 1440 × 1000 viewport. The document was visible; normal and reduced-motion contexts were separate. These are lab observations, not field performance measurements.

- A real Home → Work link created a native cross-document transition. Both root image animations lasted 220ms with no delay; their opacity endpoints overlapped symmetrically. Authored easing belongs to the CSS/keyframes; the Web Animations effect's default `easing: linear` is not proof that the CSS curve is linear.
- Hovering Work for a bounded 500ms observation window produced no document prefetch request.
- Opening the first closed Experience role changed its measured height from 50.25px to 863.125px immediately, with zero intermediate-height frames during the observation. Native state is correct, but the reading layout snaps by over 800px in this case.
- Reduced motion correctly avoided native page choreography. Its disclosure was also immediate, which should remain the reduced-motion behavior.
- Neither baseline case produced a page error.

Raw observations are retained privately as `portfolio-motion-v2/baseline.json`. They are not a claim that every route or browser has been measured.

## Research synthesis

Cross-document View Transitions can retain an ordinary multi-page architecture, provided both documents opt in; a client router is not a prerequisite.[1][4][6]

Carbon distinguishes efficient, restrained productive motion from occasional expressive transitions, and recommends movement that communicates state rather than decoration.[2]

Astro's built-in opt-in prefetch can fetch a same-site destination on hover or focus without replacing navigation; its documented data-saver/slow-network handling and browser-specific caching limits must be retained.[5]

Native `::details-content` offers a progressively enhanced disclosure styling seam; unsupported size interpolation must fall back to normal readable details, not a capped-height approximation.[7]

Nonessential interaction motion must remain controllable through the user's motion preference. The W3C guidance specifically warns about unnecessary movement; this document does not claim whole-site WCAG certification.[3]

## Selected motion thesis

**Steady frame, a traveling section rule, continuous in-page expansion.**

- **Focal continuity:** retain the masthead as a stable reading frame. Carry its small cobalt current-section rule between the familiar navigation labels, not the labels or hit targets themselves. Retain the complementary root dissolve: asymmetric image timing is not worth introducing brightness dips or orphaned page content. Do not morph a many-screen `main` between unrelated document geometries.
- **In-page continuity:** allow user-requested disclosures to open/close continuously where the browser supports intrinsic-size interpolation. Native open state updates immediately, all supplied content remains in the document, rapid reversal stays interruptible, and moving focus into content must never leave it clipped.
- **Responsiveness:** opt selected same-origin reading links into intent-based prefetch. Do not prefetch external profiles, download links or every possible archive destination on load. Do not prerender or add synthetic delays.
- **Feedback:** keep link/control hit targets still; use a coherent small timing/easing vocabulary. Retain the existing correct modal, index-follow interruption, anchor/history and research-state semantics unless measurements establish a specific defect.
- **No choreography debt:** no parallax, scroll hijacking, repeated section entrances, forced loading screens, first-render content hiding or animation library.

Budgets are design choices, not research-derived performance claims: existing paint feedback is 140ms; the section rule and native root dissolve share 220ms; supported intrinsic disclosure interpolation is 220ms. The rule uses only the incoming solid image while its bounded geometry travels, avoiding a second fading underline. Unsupported engines retain native links/details and the static current-section cue. Reduced motion disables native page transitions and leaves disclosure changes immediate. Final craft claims require frame review, not just authored CSS.

## Vertical test and validation plan

1. First demonstrate RED for a real Experience disclosure geometry transition while native open state updates immediately. Measure visible, in-viewport geometry frames: the local Chrome probe showed that native `::details-content` can interpolate even when `Element.getAnimations()` exposes no transition. Do not substitute animation enumeration or a declaration-only assertion for rendered geometry, and do not call this a field-performance measurement.
2. Implement only that disclosure slice; prove normal, reduced, rapid reversal, keyboard/focus, no-JavaScript and unsupported-feature behavior.
3. Add a separate native-navigation regression before altering the page hand-off. Keep long-page group geometry bounded and exercise real links, Back/Forward, modified clicks, mobile navigation, cold/warm destinations and incoming controller initialization.
4. Add and observe intent-prefetch coverage separately, including no external/fragment/download speculation and preference fallbacks.
5. Capture actual normal/reduced motion for matching interactions, inspect frames, and obtain a fresh independent motion verdict. Report capture limitations rather than treating a passing functional suite as craft proof.
6. Run existing security, build, type, link, content and full browser regressions through the approved preview CI. Deliver the reviewable preview without merging or changing the live site.

## Sources

[1] https://developer.mozilla.org/en-US/docs/Web/API/View_Transition_API/Using
[2] https://carbondesignsystem.com/guidelines/motion/overview
[3] https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html
[4] https://developer.chrome.com/docs/modern-web-guidance/guides/ui-behaviors/cross-document-transitions
[5] https://docs.astro.build/en/guides/prefetch
[6] https://developer.mozilla.org/en-US/docs/Web/CSS/@view-transition
[7] https://developer.mozilla.org/en-US/docs/Web/CSS/::details-content
