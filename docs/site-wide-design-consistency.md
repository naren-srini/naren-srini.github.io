# Site-wide design consistency

## Scope

This local refinement follows the request to review the entire website and make its modern design language consistent across pages. It includes the shaded research controls and preserves the published portfolio’s Figtree/cobalt/cool-white/navy identity. It is not a template replacement, a content rewrite or a publication instruction.

The current extension takes precedence over earlier action-size descriptions in `DESIGN.md`: primary and standalone secondary actions now use the shared control-label role below; the dialog footer button uses the functional control corner, not the dialog container’s corner. Existing palette, reading hierarchy, native behaviors and other documented roles remain intact. No global handbook/sidecar regeneration was performed.

## Shared roles implemented

| Role | Implementation | Use |
|---|---|---|
| Control label | `--control-label-size: .9375rem`, weight `550`, leading `1.45` | Primary actions, standalone secondary actions and research segments |
| Primary action | `.button.primary`, minimum `48px`, default `12px 20px` padding, accent/inverse fill | Work CTA, research CTA, Search submit, dialog footer Close |
| Standalone secondary action | `.text-action` / `.arrow-link`, minimum `44px`, ink, permanent underline, accent hover | Explore links, About/story/research onward actions, product-page return links, recovery navigation |
| Editorial action variant | Shared secondary type; `48px` target retained in `.story-action` | Story onward links |
| Compact phone hero action | Shared label size; reduced horizontal padding/gap only | Home actions; do not shrink the secondary label to fit |
| Functional corner | `--radius-control: 6px` | Buttons, field boundaries, selection segments |
| Selection rail | `--radius-group: 8px` | Shaded research scenario/context rails |
| Compact target | `--control-target: 44px` | Secondary actions and segmented choices |
| Reading copy | At least `1rem` on archive phone layouts | Original abstracts, project/volunteering descriptions and quotations |

Primary link and button feedback uses the same `140ms ease-out` color/filter/border/underline-color vocabulary. The actual changing filter—not an unrelated border property—has a transition on a submit button. Motion does not move hit targets; existing reduced-motion handling remains in force.

The segmented choices retain native radios behind the shaded labels. Normal display shows no radio circles; selected fill, focus and keyboard operation remain explicit. Forced-colors mode deliberately restores native visible radios and system-color selection. The inverse research field keeps its paired local colors. This is a form choice, not a misleading ARIA tab interface.

## Intentional differences retained

- Home identity, narrative page openings, research display type and product-page titles are distinct roles, not competing implementations of one heading. Home selected-work and Work index section headings remain `1.875rem` and `2rem`, respectively; other index, reading and display sections retain their role-specific scales.
- Standard page openings use `64px 0 40px`, tightening to `40px 0 30px` on phones. Story and research reading openings retain their intentional larger narrative spacing. The three engineering overviews no longer insert an extra Back row ahead of their titles; the same link remains after the reading content.
- Inline citations inherit their reading context. They are not button-sized secondary actions. Contact’s channel links remain `1.75rem` heading actions; compact dates, statuses, source notes, utilities and metadata retain their appropriate smaller roles.
- Native record/abstract disclosures and the larger full-profile disclosure keep their purpose-specific hierarchy and native markers. They were reviewed, not arbitrarily restyled into a universal card/accordion.
- Editorial records remain open and rule-separated. Supporting surfaces retain semantic soft/surface colors; native dialogs keep their distinct `24px` container corner and elevation, with the circular icon close control.
- Illustrations retain intrinsic geometry, intentional art palettes and conceptual/synthetic disclosures. No production screenshots, metrics, assets or claims were invented.

## Search and reading corrections

The short Search submit label does not flex-shrink or split within its word. The no-results sentence retains its wording while making “browse selected work” a real `/work/` link. Results and empty-query updates remove stale recovery content. Safe DOM text/node construction, request-order guards, real Pagefind search and the no-JavaScript fallback remain intact.

Phone archive reading no longer drops to `.9375rem`. Compact metadata is not enlarged indiscriminately, and no responsibility, date, issuer, expiration, quotation, abstract or link is omitted.

## Route coverage

The audit inventories were checked programmatically against the application’s route list: **19 unique routes, no missing or duplicate entries**. Every route was inspected in rendered desktop and phone layouts, with additional tablet, enlarged-default-font and interaction checks. Unchanged pages inherit the common system rather than receiving unnecessary local overrides.

| Route | Local refinement / reviewed treatment |
|---|---|
| `/` | Shared actions; readable phone action label; shaded comparison segments |
| `/work/` | Shared project Explore actions; preserved aligned project composition |
| `/research/` | Consistent phone reading type; preserved publication/status/abstract records |
| `/experience/` | Shared shell; retained coherent chronological layout, index and native role disclosures |
| `/about/` | Shared story actions; retained native full-profile reading and complete records |
| `/projects/` | Consistent phone reading type; retained complete local index and original descriptions |
| `/community/` | Consistent phone reading type; retained attributed recommendations and volunteering |
| `/credentials/` | Shared shell; retained all issue/status/expiry/issuer/verification fields |
| `/story/` | Shared narrative actions; retained readable legacy-route behavior |
| `/work/evaluation-observability/` | Consistent opening placement; existing return action follows reading |
| `/research/safety-signals/` | Shared onward actions and shaded controls; retained bounded research evidence |
| `/search/` | Shared primary action, intact label and working no-results recovery |
| `/contact/` | Shared shell; retained intentional channel-heading actions and responsive layout |
| `/work/agentic-systems/` | Consistent opening placement; existing return action follows reading |
| `/work/research-to-production/` | Consistent opening placement; existing return action follows reading |
| `/work/products/advisor-underwriting/` | Shared return action; retained focused product reading and attribution |
| `/work/products/group-benefits/` | Shared return action; retained focused product reading |
| `/work/products/voice-bot/` | Shared return action; retained focused product reading |
| `/404.html` | Shared secondary recovery action and shell; retained real Work destination |

The optional suggestion to collapse the phone project index was not adopted: all titles and direct destinations remain visible, and the audit did not establish a functional defect requiring another disclosure.

## Verification evidence

Task-local evidence lives under `~/.hermes/cache/scratch/site-consistency/`. `verified-audit-inventory.json` records exact route-set verification. The focused role tests recorded meaningful RED failures for mismatched primary/secondary type, missing own-property hover timing and the 13px phone action override before GREEN implementation. The Search and archive/overview changes have separate test-first regression modules. Final production-build, regression, visual and independent-review results are recorded in `docs/site-wide-design-verification.md`. The local browser run retains one strict motion-timing failure also reproduced against the unchanged published site; it is not an all-green run. The review is not itself a release or accessibility/performance certification.
