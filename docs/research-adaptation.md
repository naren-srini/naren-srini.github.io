# Research-to-portfolio refinement

## Scope
The existing Astro/Figtree/cobalt portfolio was treated as a shareable baseline. The primary audience is hiring leaders; the intended outcome is a role conversation after assessing fit and contribution. This was a targeted implementation pass, not a redesign, a new archive rewrite, or a deployment.

## Applied recommendations

| Research principle | Observed gap | Implemented change |
|---|---|---|
| Familiar navigation and native keyboard behavior | With the phone menu still expanded behind a product dialog, the document Escape handler prevented native modal cancellation. Reproduced on Home and Work. | The menu yields Escape while a native modal is active. The first Escape closes the modal and returns focus to its product trigger; the second may close the background menu. |
| Stable loading and progressive enhancement | On cold mobile loads, the full fallback navigation appeared before the module collapsed it, moving main content from y=423 to y=65. | A small classic head bootstrap reserves the collapsed enhanced shell. On window load it releases the pending state; no JavaScript and failed modules still expose ordinary navigation links. |
| Reader-relevant CTA, without pressure tactics | The closing/contact copy welcomed general product discussions but did not explicitly name a role conversation. | Updated only the homepage closing paragraph and Contact introduction. Kept the existing headings, layout and genuine LinkedIn/GitHub links. No availability claim, inferred email or fake form. |
| Load only what the current page needs | KaTeX styles/font declarations were loaded globally on Home, Work and Contact despite no math there. | Moved the stylesheet import from the shared layout into InlineMath. Both research pages retain correctly styled math. |

## Preserved deliberately
The six familiar destinations, breadcrumbs, responsive layout, Figtree/cobalt identity, light/dark themes, whole-product narrative, normal-link product fallbacks, supplied archive and source boundaries remain intact. Product names, personal/team distinctions, role-scoped metrics, Submission status and illustrative research labels were not rewritten. No extra cards, carousel, portrait, newsletter, scarcity language or new tracking was added. Existing titles/canonicals and static HTML were retained rather than churned to satisfy a generic marketing checklist.

## Test-first evidence
- Overlay test: failed with the dialog still visible after Escape on both Home and Work; passed after the minimal priority guard. The original menu-only Escape path still passes. The DOM locator remains usable after native modal dismissal.
- Loading stability test: failed at CLS 0.335510 on Home and 0.364288 on the research case; the dominant shift was the navigation moving main content by 358px. Passed after shell reservation.
- Contact intent test: failed because neither invitation named a role; passed after the targeted copy change.
- Math scoping test: failed because all three non-math pages loaded KaTeX font declarations; passed after scoping, with both research pages still using the KaTeX font family.
- Fallback regression: verifies JavaScript disabled and a restrictive test CSP allowing the classic bootstrap but blocking deferred/inline modules. Merely aborting .js files was insufficient because Astro inlines small modules; the final test verifies the navigation is actually uninitialized, visible and usable.

## Executed verification
- Production build: 19 pages; Astro checked 82 files with zero errors, warnings or hints. Existing empty content-loader notices are intentional.
- Complete production browser suite: 66 tests passed in 176.930 seconds.
- Node suite: 24 tests passed.
- Internal links: 19 HTML pages, 80 distinct local targets, no broken targets.
- Additional responsive/text-spacing matrix: 24 checks across light/dark, 320/768/1440 CSS pixels and Home/Work/Contact/research case; 320px cases include the WCAG text-spacing override conditions. No measured document overflow or page errors.
- Lint, source formatting checks and whitespace checks passed.
- Scoped Impeccable source detector returned an empty finding list. An earlier invocation used an invalid flag and ran no analysis; the corrected positional-file invocation succeeded. This is not a comprehensive rendered accessibility audit.
- Eight fresh after-captures were opened: five light captures plus dark Home, 320px dark Contact and dark mobile product dialog. Source/DOM/tests, not image OCR, are authoritative for exact copy and product names.

## Local performance samples
Single cold Chrome samples at 4x CPU, 100ms network latency and 1.6Mbps download. These are local lab observations, not field Core Web Vitals or an INP measurement. LCP varied between runs and is not claimed to have improved.

| Page | Width | CLS before | CLS after | Encoded CSS bytes before | Encoded CSS bytes after |
|---|---:|---:|---:|---:|---:|
| `/` | 1440 | 0.004269 | 0.004269 | 18501 | 10789 |
| `/` | 390 | 0.335510 | 0.000780 | 18501 | 10789 |
| `/work/` | 1440 | 0.000073 | 0.000073 | 16722 | 9010 |
| `/contact/` | 390 | 0.000011 | 0.016834 | 16722 | 9010 |
| `/research/safety-signals/` | 390 | 0.364288 | 0.029558 | 19318 | 19557 |

CSS byte counts exclude HTML and other resources. Research keeps its math CSS; a separate route-specific stylesheet is intentional. The measured contact CLS increased slightly after the invitation changed its line wrapping, but remains below 0.1 in the sample. No universal speed claim follows from these runs.

## Limitations and review
No physical-device, screen-reader, Safari/Firefox matrix, browser-default-font/OS text-scale or field-user performance test was completed. This pass does not claim WCAG conformance or that every generic recommendation required a code change. External automated-access restrictions from the earlier link audit were not reclassified or bypassed. All changes remain local and uncommitted; no push, merge, Pages setting or public deployment occurred. Independent code review passed for the exact refinement packet (8 files, 9 hunks, 16,268 characters), with no blocking correctness or security findings. The bounded visual finish review returned `ship` after validating all five required desktop/mobile/dark captures; no material visual fixes were found. Neither reviewer reran browsers or tests. The code review suggested an optional additional delayed-module regression; blocked-module and no-JavaScript recovery, cold throttled loading and successful initialization are already covered, but a deliberately held module response was not separately exercised.

## References
- Research brief: `/Users/srinnar/.hermes/cache/scratch/naren-portfolio-design-research.md`
- https://developer.chrome.com/docs/modern-web-guidance
- https://www.orbitmedia.com/blog/web-design-tips/
- https://www.hostinger.com/ca/tutorials/what-makes-a-good-website/
- https://web.dev/articles/vitals
- https://www.w3.org/TR/WCAG22/

Evidence is in `.impeccable/review/research-adaptation/`: before/after measurements and captures, responsive-spacing-checks.json, comparison.json, code-diff.patch and static-scan.json.
