# Reader-experience and discovery refinement

## Scope and research decisions

This pass extends the published Figtree/cobalt portfolio, based on `main` commit `a32cc154b0898a6df2fa7382dfeb6e6a71cdcf2d`, on local branch `improve/reader-experience`. It is not a redesign or a new publication. Hiring leaders assessing fit and starting a role conversation remain the primary audience.

Revisited the complete supplied Orbit and Hostinger articles. Their useful recommendations are clear hierarchy, familiar navigation, readable copy, relevant evidence and straightforward calls to action—not a requirement to add every marketing feature.[1][3] The earlier research mapping remains in `docs/research-adaptation.md`; its navigation, loading stability, contact intent and route-scoped math improvements are retained.

Modern Web Guidance is already installed as exact project-local development dependency **1.0.3**, with the reviewed Hermes adapter. `pnpm mwg --version`, search, and retrieval worked. Retrieved `typography` and `respect-os-text-scale` to inform this pass. The official project describes this as agent guidance/tooling, not a website runtime dependency or an accessibility certificate.[2] No duplicate installation, unpinned updater, telemetry, hook, new browser dependency or global package-registry change was introduced.

WAI's explanations of text resizing and reflow inform the testing boundaries.[4][5] Browser-default font preferences, page zoom and OS text scaling are distinct mechanisms; the tests below do not claim to cover all three.

## Demonstrated gaps and applied changes

| Gap | Evidence before changes | Applied change |
|---|---|---|
| Larger browser font preferences did not enlarge reader text | Chrome's root font followed 16/24/32px preferences, while About/research paragraphs stayed 17px. The auditor's 16px and 32px screenshots were pixel-identical. | Converted authored fixed-pixel font sizes, including component/mobile overrides, to equivalent `rem` values in eight portfolio stylesheets and Contact’s scoped styles. Left the root size under browser control. |
| Enlarged words and menu utilities needed real reflow | After text began enlarging, tests exposed horizontal overflow, an anchor obscured by the phone header, fragmented badge/utility labels and an unnecessarily clipped native appearance value. | Added natural emergency word wrapping; allowed the phone wordmark to share its row with Menu; protected the badge from shrinking; let utility groups wrap; made the appearance width cap font-relative. No router, new widget or JavaScript layout observer was added. |
| A screen-hidden skip link leaked into print | Real A4/Letter PDFs repeated “Skip to content” over body content, including the Canada Group Benefits line. | A print-only rule removes the skip link from paper. Keyboard-visible screen navigation is retained. |
| Discovery policy mixed utility/alias URLs with canonical content | Sitemap advertised `/search/` and `/story/`, although Story canonicals to About; Search had no crawler noindex instruction. | Excluded Search and Story from the sitemap. Added a separate, default-false `noindex` layout option, enabled only for Search and 404. Pagefind's `searchable` flag remains independent. |

The legacy Story route stays readable, HTTP 200, with its About canonical—not a `noindex` substitute for canonical consolidation. This follows Google's guidance to keep sitemap and canonical signals consistent and not use noindex as a canonicalization mechanism.[6] The sitemap still includes all 16 real content URLs; Contact remains indexable.

## Test-first evidence

- Preference regression: About paragraph stayed **17px** instead of **25.5px / 34px** under 24px / 32px browser defaults. Passed after relative type conversion, including research copy, native controls, product descriptions and navigation.
- Reflow regression: newly enlarged content overflowed narrow pages. Passed after wrapping; subsequent header/utility regressions drove the bounded layout changes rather than shrinking text back down.
- Anchor regression: the target began at **117.0625px**, behind a header ending at **122.1875px**. The phone wordmark adjustment resolved it. Later checks also cover 768/1024/1440px widths.
- Menu regression: the badge split across two text rectangles. After fixing that and utility wrapping, the appearance select still measured **108px** against a **130px** native intrinsic width. Font-relative width and wrapping resolved these checks; labels remain single readable words.
- Contact supplement: scoped channel headings stayed **28px**, not **42px / 56px**, under larger preferences. After conversion, a 768px/32px-font test exposed “LinkedIn” wrapping to **126.53125px** rather than its **63.28px** single-line height. A font-relative 37.5em stacking breakpoint resolved it while retaining the ordinary 600px threshold.
- Print regression: the skip link's print display was `block`, not `none`. The print rule passed while first-Tab screen focus still exposes the link. A role locator initially timed out after the link correctly left the print accessibility tree; the test now retains its stable DOM locator.
- Discovery cycles separately failed for the two unwanted sitemap entries, Search's absent noindex, and 404's absent noindex. Production builds then passed each cycle. Content/canonical completeness, no-JavaScript Story and search fallbacks remain covered.

## Final executed checks

- **79 production-browser tests passed**, 263.456 seconds, against `http://127.0.0.1:4325`.
- **30 Node tests passed**; lint, scoped CSS/layout formatting and Git whitespace checks passed.
- Production build: **85 Astro files, zero diagnostics**, **19 generated HTML pages**. Existing empty post/page-collection glob notices remain intentional.
- Pagefind: **16 indexed pages / 2244 words**. Built links: **80 distinct local targets, no broken targets**.
- Enlarged-text matrix: **108 observations** across **18 content/utility routes**, browser defaults **24/32px**, and widths **320/768/1440px**. No document-level horizontal overflow or page errors. This is actual Chrome `Page.setFontSizes` with root calibration, not an author-style simulation or a physical-device claim.
- Enlarged keyboard/native controls: Menu/Escape, product modal/Escape, policy-context selection and reset; sticky-anchor clearance checked at 320/768/1024/1440px.
- Real Chrome PDFs: light/dark A4 and light US Letter retained identity and product text, with **zero skip-link occurrences** in each. No physical-printer test was performed.
- Default-size visual preservation: four fresh after-captures are **byte-identical PNGs** to their corresponding before-captures, with identical recorded text/layout metrics: 1440px Home, 390px Home, 320px dark Contact and 768px dark research case. This is bounded evidence, not a whole-site pixel-fidelity score.
- All **238 font declarations** in the eight stylesheets were mechanically checked against the base commit for equivalent 16px-default values. This count includes unchanged/inherited declarations; it is not a claim that every declaration was pixel-sized. Contact’s two scoped font rules were also converted to equivalent relative values and checked separately.

The manual source detector returned advisory type-ramp/documentation variants and existing radii, not a clean zero-finding scan. Their sizes and radii were not changed merely to satisfy the detector; numerical type equivalence and rendered evidence are recorded separately. No whole-site security or accessibility certification is implied.

## Deliberately not added

No portrait/stock persona, fabricated outcome, new essay, fake contact form, newsletter, scarcity copy, tracking, additional social badges or carousel. Genuine source links and approved recommendations remain. The limited-availability OS `text-scale` opt-in was not enabled, and no experimental feature was needed. Existing native navigation, no-JavaScript reading, reduced motion, theme behavior, Submission status, illustrative labels and individual/team attribution remain intact.

## Evidence and limits

- Browser/print evidence: `/Users/srinnar/.hermes/cache/scratch/naren-reader-review/`.
- Independent audit inputs: `/Users/srinnar/.hermes/cache/scratch/naren-reader-audit/` and `naren-discovery-audit/`.
- Exact source diff, hashes, font-equivalence check and detector output: `.impeccable/review/reader-experience/`.
- Regression files: `tests/test_reader_preferences.py`, `tests/test_discovery_policy.py`, `tests/test_contact_preferences.py`.

Chrome on macOS only. No Safari/Firefox matrix, screen-reader session, native Windows High Contrast, OS scaling, physical mobile device, physical printer, field Core Web Vitals or search-ranking outcome was verified. No commit, push, merge, hosting-setting change or deployment was performed in this pass.

## Sources

[1] https://www.orbitmedia.com/blog/web-design-tips
[2] https://developer.chrome.com/docs/modern-web-guidance
[3] https://www.hostinger.com/ca/tutorials/what-makes-a-good-website
[4] https://www.w3.org/WAI/WCAG22/Understanding/resize-text.html
[5] https://www.w3.org/WAI/WCAG22/Understanding/reflow.html
[6] https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls
