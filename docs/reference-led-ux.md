# Reference-led UX — approved preview iteration

## Scope and authority

The user approved: **“Apply the full direction to the preview, including a guarded desktop Lenis trial.”** This is approval to refine the existing feature preview, not to merge or publish production. Baseline preview revision: `ed8db351312e84471d14d9c03a1eb56136518cbb`; production main remains outside this iteration.

The full reference study covered 24 UX/Product directory entries (23 distinct sites), plus Devin Harold and Brittany Chiang v4. Two inaccessible sites and two protected selected cases remain explicit research gaps. Observations are not field-performance or accessibility certification.

## Selected direction

**A quiet personal introduction, then inspectable evidence.** The homepage supports hiring leaders assessing research-to-production engineering. Keep Naren Srini, the Figtree/cobalt world, six familiar navigation paths, truthful team/individual contribution boundaries and the full professional archives.

- **Opening composition:** reduce simultaneous introductory blocks rather than shrink body copy; preserve the full approved explanation in the next reading layer. Selected Work should precede the long delivery walkthrough without deleting that walkthrough.
- **Focal entrance:** one 600–800ms hero fade with at most 8px rise, not a blocking preloader; repeat visits/history restores should not replay a long opening. Values are prototype choices, not copied reference measurements.
- **Evidence arrivals:** selective once-only 300–450ms major-group reveals, not every paragraph; no replay on reentry. Never delay hash targets, keyboard focus or reduced-motion reading.
- **Scroll feel:** trial Lenis on appropriate fine-pointer desktop input only, with native touch/reduced-motion fallback, accurate native anchors/history and interruption recovery. No copied custom hash router or unbounded wheel interceptor.
- **Résumé:** deferred until the user supplies a current, publicly shareable PDF. No placeholder link or archived graduate résumé presented as current.

Bryn’s slow authored entrance was reproduced on Home, not on the current Work listing; its sampled Work cards did not reset/reveal on reentry.[27][50]
Devin’s sparse composition uses Nohemi Light/Bold, narrow prose and few competing first-screen blocks; adapt hierarchy within the existing identity rather than copying font files or biography.[51]
Jessica’s wheel feel is source-backed Lenis easing, not CSS anchor smoothing alone.[52][75]
Brittany’s sampled About reveal stayed visible on reentry; borrow that policy, not the blocking loader or reduced-motion anchor animation.[53]

## Progressive-enhancement contract

- Default DOM and CSS remain readable before enhancement, without JavaScript and when modules/observers/imports fail.
- Reduced motion settles immediately; dynamic preference changes cancel active nonessential movement.
- Native cross-document navigation, modified clicks, focus, fragment history and browser restoration remain intact.
- Reveal only selected top-level Home/Work evidence groups; do not animate the full Experience archive or long research prose.
- Keep pointer targets stationary, technical plots readable and dialog/nested-scroll ownership intact.
- Hide no essential content behind animation completion, and restore visible state for print, focus and direct links.

## Validation path

Implement vertical RED → GREEN slices in hosted CI: first actual hero fade, then once-only reveal behavior, then guarded real wheel interpolation. Preserve all prior assertions unless the newly approved content order deliberately supersedes a presentation-only test.

Application builds/tests remain hosted; local metadata/lockfile work must not execute project hooks/scripts or install node_modules. Inspect the exact published Lenis API, package license and generated lockfile; preserve existing lockfile documents and narrow advisory overrides.

Before handoff: current root advisory check, lint, Node regressions, complete build/search, types, internal links and full browser/content suite; actual normal/reduced paints; desktop/mobile/short viewport, keyboard/history, no-JS/failure, reversal/nested-dialog checks; independent source and scoped motion review. No claims of physical-device or field-FPS certification.

## Implemented preview, evidence and remaining gates

### Implementation

- **Composition and content:** Selected work now precedes all seven Delivery stages. The full approved long introduction moves into the Delivery intro slot, unchanged at `1.0625rem / 1.8`; selected-work contribution copy remains at least `1rem`, including on phones. Protected copy/data and individual/team contribution boundaries are unchanged.
- **Entrances:** the first eligible Home visit per session uses a 720ms fade with at most 8px rise. Repeat visits, fragment entries and history restores bypass it. Selected initially below-viewport Home/Work evidence groups use once-only 380ms opacity arrivals; they do not replay on reentry. Focus, fragments, restoration, print, reduced motion and enhancement failures preserve readable content.
- **Scroll trial:** Lenis is pinned to exactly **1.3.30**, under the MIT license; the distributed copyright and permission notice is retained at [`public/licenses/lenis-MIT.txt`](../public/licenses/lenis-MIT.txt) and served at `/licenses/lenis-MIT.txt`. Its one-second wheel interpolation is eligible only on visible screen documents at least 761px wide, with fine-pointer hover, no reduced-motion preference, supported APIs and no open dialog or modal hold. Only cancelable, unmodified, predominantly vertical wheel input is accepted. Touch, modified/horizontal wheel input, nested reading/control regions and unsupported or failed enhancement retain native handling. Media/visibility/page-lifecycle changes suspend the instance; modal holds suspend before body locking and resume after restoration. Pointer, native keys, focus, links, hash/history and externally diverged scroll input reset stale inertia without preventing native defaults. No content wrapper, route interceptor or replacement anchor/history handler was added.

### Evidence at `e15e2d73f1a1887a1c2e0150f2f3053230f68388`

- [Hosted CI and PR checks](https://github.com/naren-srini/naren-srini.github.io/actions/runs/47914837084) passed: root dependency advisory check, lint, Node regressions, complete build/search, types, internal links, fast tracers and **149 browser/content tests**. Pages deployment was skipped by branch gates.
- Scoped deployed-build Chrome input QA recorded **24 passed, 0 failed and 2 blocked** cases after deduplication. Physical/OS gestures and genuine hidden-document visibility remain blocked, not passed. Native-scrollbar takeover passed in the deployed preview and with the explicit pointer-reset path disabled, exercising the scroll-divergence guard; disabling both resets failed the negative control. Current Chrome emitted DOM `pointerdown`, so these controls do not establish its absence during native-scrollbar interaction.
- Independent source reviews passed for Hero, composition, reveals, Lenis and the 19-line scrollbar correction. All 13 standalone reveal controls passed on the earlier `0769326` preview. These results support behavior within their scope, not approval of every painted onset.

### Manual gates and limits

The motion review's final disposition remains **manual handoff, not ship approval for the new Hero or reveal onset**, after one bounded recapture. Cold normal/reduced-motion desktop and phone first paint, a painted Home reload, and the normal-motion research arrival's early paint remain unresolved because of capture-tool limits. No site bug was established. Painted research reentry and reduced-motion arrival were supported by the available evidence; they do not close the missing onset/reload review. Do not start further capture loops in place of that manual review.

The current, publicly shareable résumé PDF remains unprovided and deferred; no placeholder or archived substitute is approved. This remains an implemented preview, not authorization to merge or publish. The checks are not field-FPS measurements or universal accessibility/security certification.

## Sources

[27] https://www.bryntaylor.co.uk
[50] https://www.bryntaylor.co.uk/work
[51] https://devinharold.com
[52] https://www.jessicagoldmandesign.com/services
[53] https://v4.brittanychiang.com
[75] https://www.jessicagoldmandesign.com/js/main.js?v=mxcosn3b
