# Lenis + Astro integration

## Scope and baseline

The portfolio already declared and used `lenis: 1.3.30`. This change hardens that existing integration rather than creating a second smoother or installing an obsolete package. The repository remains pnpm-managed; the requested `npm run build` was executed successfully without npm install or a second lockfile. Existing uncommitted visual/content work is preserved. No push, merge or publication is authorized.

The portfolio is an Astro multi-page application with browser-native cross-document View Transitions, not Astro ClientRouter. No router or UI hydration framework was added.

## Project structure

- `src/components/SmoothScroll.astro`: the sole shared integration entrypoint. Imports the exact installed vendor stylesheet, `lenis/dist/lenis.css`, in frontmatter; its ordinary processed `<script>` imports and calls `initializeScrollMotion()`.
- `src/layouts/PortfolioLayout.astro`: renders `<SmoothScroll />` after the main reading content, replacing its previous side-effect controller import. Every portfolio route receives the same integration. The component adds no wrapper or visible markup.
- `src/scripts/scroll-motion.ts`: owns the only Lenis instance, deferred vendor import, eligibility, event listeners, lifecycle invalidation, and exported modal-hold API. `product-dialog.ts` imports the hold API from this same module; it does not initialize a separate instance.
- `tests/test_lenis_integration.py`: eight focused production-browser tests, including actual wheel input, native anchors, listener cardinality, lifecycle teardown, reduced motion, phone fallback, dialogs, missing browser APIs, native cross-page navigation and native-index input during outer inertia.

Astro processes an attribute-free script as a bundled deferred module and deduplicates it per page. Do not mark the npm-importing script `is:inline`, use `define:vars` on it, instantiate Lenis in `.astro` frontmatter, or add React hydration just for scrolling. A conventional static import is `import Lenis from 'lenis'`; this controller deliberately uses the equivalent default export from `import('lenis')`, so ineligible devices do not need to initialize the vendor.

## Initialization and lifetime

The exported initializer now has a module-level idempotence guard and explicit no-window/no-document early return. Optional browser APIs are checked before enhancement. Vendor loading is cached once; generation tokens reject stale async imports after suspension or DOM changes.

Only Lenis owns the continuous animation loop (`autoRaf: true`). The controller's separate requestAnimationFrame is a one-shot, coalesced initialization scheduler, not a second ongoing driver. Do not add a manual `lenis.raf()` loop or GSAP ticker while autoRaf is active.

Existing visibility, media-query, pagehide and pageshow handling remains. Before `astro:before-swap`, the outgoing instance is destroyed and pending initialization invalidated; `astro:page-load` resumes at most one eligible instance. Five repeated page-load events were tested without duplicate non-passive wheel listeners. These events were dispatched to test the hook contract: ClientRouter itself was not enabled or claimed as end-to-end tested. A future SPA migration still requires reviewing every other page controller.

## Settings and mobile policy

Existing tested settings are retained:

| Setting | Value / rationale |
|---|---|
| `duration` | `1` second; retain the established desktop feel, not an FPS guarantee |
| `autoRaf` | `true`; one vendor-owned loop |
| `smoothWheel` | `true` |
| `syncTouch` | `false`; preserve browser/OS touch momentum |
| `respectReducedMotion` | `true`, plus the application's stronger native-only eligibility gate |
| `autoToggle` | `false`; preserve the explicit dialog hold and avoid overflow-transition coupling |
| `allowNestedScroll` | `true`; retain native scrolling in nested reading/control areas |
| `anchors` | `false` intentionally; native anchor/history/focus remains authoritative, with inertia reset before default handling |
| `stopInertiaOnNavigate` | `false`; the application already resets before link defaults and native page lifecycle |

The installed 1.3.30 animation implementation prioritizes duration/easing before lerp; this was checked because the README table's lerp warning is inconsistent with that implementation. The one-second setting is therefore supported by the version actually shipped here, not inferred from a historical snippet.

Smoothing is eligible only on visible screen documents at least 761px wide, with a fine primary pointer/hover and no reduced-motion preference. The policy also excludes open dialogs and active modal holds. Phone/touch interaction remains native: forcing touch synchronization is not an optimization and has documented older-iOS caveats. A desktop reduced-motion change destroys the instance immediately; switching back or resizing restores at most one instance if eligible. Print and missing optional APIs also retain native reading.

Known native islands include the Experience index, delivery guide, modal body, mobile navigation, form/editable controls, code/math displays and horizontal table wrappers. Lenis's nested-scroll fallback traverses the DOM on input; correctness is preferred here over removing that safety net without profiling. No inertial wrappers, transformed page roots or synthetic history restoration were introduced.

## Anchors: why this integration does not blindly set anchors:true

The generic Lenis README recommends `anchors: true` when Lenis owns anchor scrolling. This portfolio intentionally preserves native fragment semantics instead. Capture-phase pointer/key/focus/link handling resets active wheel inertia before browser defaults; hash/history handling also cancels stale inertia. Lenis writes the actual document scroll position, and this installed version makes its own writes with `behavior: 'instant'`.

Consequently native anchors can continue to use existing CSS `scroll-behavior`, sticky-header `scroll-padding-top`, target `scroll-margin-top`, URL fragments, focus and Back/Forward. Tests exercised an anchor during wheel inertia and checked it was not pulled away for a subsequent observation interval; existing research, delivery and career anchor/history tests passed. No blanket preventDefault or parallel Lenis.scrollTo click handler was added.

If changing to Lenis-owned anchors later, audit native fragment/history/focus and dynamic header offsets first; do not activate both anchor ownership models.

## CSS, framework and transition cautions

1. Import the installed stylesheet, not CSS copied from a different Lenis release. In 1.3.30, `html.lenis` and its body use height:auto; avoid conflicting fixed-height/overflow-hidden page wrappers. This project has no new wrapper or body/main transform.
2. The current stylesheet does not contain the older blanket `.lenis-smooth {scroll-behavior:auto !important}` recipe. Do not paste it blindly: this application's native anchors deliberately retain their existing smooth behavior. Lenis's explicit instant writes were verified against installed source and browser behavior.
3. Tailwind is installed, but this portfolio uses its shared portfolio styles rather than a new Tailwind scroll container. Audit `h-screen`, `h-full`, `overflow-hidden`, `scroll-smooth`, `scroll-auto`, scroll-snap utilities and important/cascade-layer overrides before adding them to the root. Package presence alone does not establish a conflict.
4. Vendor CSS makes `.lenis:not(.lenis-autoToggle).lenis-stopped` use overflow:clip. The app suspends/destroys before fixing the body for a modal and resumes only after release; do not replace this with a permanent stopped state.
5. `autoToggle` can add root overflow transitions and is deliberately disabled. Existing modal/disclosure CSS and browser-native View Transitions must not be overwritten to make autoToggle work.
6. Vendor CSS suppresses iframe pointer events during smooth scrolling, and iframe wheel events cannot reliably bubble to the parent. There are currently zero iframes on the inspected homepage; embedded media/maps require separate future testing.
7. CSS scroll-snap is not a supported drop-in with Lenis; use a deliberately designed snap integration if needed. No snap feature was added.
8. Browser/OS limits remain: Safari refresh/low-power caps, older fixed-position behavior and older-iOS touch caveats cannot be certified from Chromium viewport emulation. No physical iOS/Android testing or field-FPS claim was made.

## Verification

- `npm run build`: passed; Astro checked 98 files with 0 errors/warnings/hints and generated the production site/search index. Existing empty post/page-directory loader notices remain.
- `pnpm exec tsc --noEmit -p tsconfig.json` and ESLint: passed.
- Direct Node import and invocation with no window/document: passed, demonstrating safe no-DOM execution of the exported initializer.
- Two red/green slices recorded: outgoing Lenis survived a before-swap event before the fix; vendor stopped-state CSS was absent before the shared component stylesheet import. Both passed after their corresponding changes.
- All eight new integration tests passed. A standalone wheel run recorded 44 samples, 17 distinct intermediate positions and settled at the requested 400px. A broader run recorded 23 samples / 12 distinct intermediate positions, also settling correctly. These are local observations, not FPS guarantees.
- The independent version-matched audit highlighted that automatic nested-scroll detection can return before an ancestor prevent callback; native nested scrolling alone does not guarantee outer inertia cancellation. An additional real-input Experience-index regression passed without implementation changes: the inner reader remained uncancelled and scrolled natively while the outer document stopped at its event-time position. Known current scrollers are explicitly covered; new unlisted nested widgets still need their own interruption test and native-island registration.
- Combined production-browser regressions: 35 tests, 34 passed. New integration, existing modal behavior, delivery/career navigation, native anchors/Back/Forward and real cross-document transition checks passed. The one failure is the existing strict all-frames-within-50ms timing assertion. It also failed against the unchanged public site in a fresh comparison. The assertion, threshold and wheel duration were not weakened; smooth frame pacing remains an open environment-dependent validation caveat.
- Console warning/error capture across all six primary route destinations found none, including no duplicate-instance or missing-DOM warnings. The lifecycle test also observed one non-passive Lenis wheel listener when active and zero after teardown.
- Phone/touch emulation and live reduced-motion/resize tests retained native scrolling. These are Chromium emulation checks, not physical-device certification.
- Visual layout captures inspected at 1440 and 390px; no clipping or unexpected root transforms. Native browser eligibility confirmed Lenis 1.3.30 after the asynchronous viewport/media reconciliation, rather than treating an immediate pre-frame snapshot as initialization failure.
- Built-link validator: 19 HTML pages / 88 distinct local targets, no broken targets. New component detector: no findings. No dependency or lockfile change.
- Scoped new component/controller formatting passed. The existing conditional inline script in PortfolioLayout triggers a Prettier-Astro parser error in both HEAD baseline and the modified file. Baseline verification explicitly bypassed the repository's broad ignore file after discovering scratch copies were otherwise silently ignored. Astro compilation/type/lint checks pass; no unrelated formatting-policy change was made.

## Sources

- Version-matched Lenis README: https://github.com/darkroomengineering/lenis/blob/v1.3.30/README.md
- Current Lenis README, compared rather than assumed version-compatible: https://github.com/darkroomengineering/lenis/blob/main/README.md
- Astro processed client scripts, deduplication and server/browser separation: https://docs.astro.build/en/guides/client-side-scripts/
- Astro MPA vs ClientRouter and lifecycle events: https://docs.astro.build/en/guides/view-transitions/
- Installed authoritative API/CSS inspected: `node_modules/lenis/dist/lenis.d.ts`, `lenis.mjs`, `lenis.css`.

Older 2024/2025 snippets are useful context, not a reason to downgrade this installed application or copy obsolete package names/options. Use `lenis`, not an additional legacy CDN/package alongside it.

Local production preview: http://127.0.0.1:4325/ . Nothing committed, pushed or published.
