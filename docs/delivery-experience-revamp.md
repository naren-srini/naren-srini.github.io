# Delivery journey and Experience redesign

## Latest user direction

Improve the Experience design with visible date/year and duration references. Move Selected Work to a more useful position. Replace the vague model-versus-product heading with an explicit explanation of how Naren delivers. Make that explanation modern, interactive and readable without clicking through individual stages.

## Decision and spatial thesis

Preserve the approved Figtree/cobalt identity and six-link navigation. Change the structure inside the two requested surfaces, not the site's visual world.

Home reading order: **identity → how I deliver AI products → selected work as evidence → research evidence → personal background/recommendation → role conversation**. Use **How I deliver AI products.** as the delivery heading. Replace the click-to-swap lifecycle with a continuous seven-stage narrative. Fold the redundant home practice essay into the journey's existing deeper-reading links; the complete biography, technical methods and career detail remain on About/Experience/work overviews.

Experience: use a dated reverse-chronological career navigator and a legible role timeline. Every index entry and role header shows the source date range and duration. At desktop sizes the index can remain alongside the role being read. On a phone, use a compact horizontally scrollable index rather than another tall wall of role links above the actual career content. Concurrent roles remain explicitly concurrent; the graphic is not a proportional employment-duration chart.

## Motion thesis

- Focal sequence: delivery stages become current as the reader naturally scrolls, with a coherent progress guide.
- Continuity: the current stage/role updates automatically; optional native anchors allow jumping ahead.
- Control: do not autoplay the document, intercept wheel/touch input, replace history/hash while reading, steal focus or repeatedly announce scroll state.
- Auto-follow may move only the overflowed navigator within its own scroller. It must not move the document unless the reader explicitly activates a jump link.
- Motion is bounded state/progress feedback, not entrance animation on every paragraph. Reduced motion retains clear current-state color/weight with spatial movement removed.
- All essential stage and role content is visible or natively disclosed without JavaScript; module failure cannot hide it.

## Acceptance

- All seven delivery stages readable in DOM order without clicking; the reader's scroll controls the sequence.
- Selected Work follows the delivery journey and keeps its working quick views/full-page links.
- All 13 role records remain, with exact source dates/durations, role details, figures and team boundaries.
- Native links, keyboard focus, sticky-header clearance, Back/Forward, no-JavaScript and script-failure reading remain usable.
- Reflow at 320/390/768/1440px and enlarged browser-default text; paired light/dark and normal/reduced motion.
- Run regression tests, inspect real before/after renders and record actual motion. Independent layout/motion review and current documentation precede completion. No push or publication is authorized by this pass.

## Baseline and references

Four real production-preview baseline screenshots are in `.impeccable/review/delivery-experience/before/`; they predate current copyediting but represent the incumbent layout. Both scoped layout detector runs returned no findings; the user's hierarchy/date-reference concerns are not disproved by that mechanical result.

MDN guidance consulted: CSS scroll-driven animation timelines and `prefers-reduced-motion`. CSS timelines are progressive enhancement; source content must remain readable without animation support.
