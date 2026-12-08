# Responsive copy corrections

## User correction
The homepage statement should use one line when there is room and resize responsively. Review similar issues and test them manually. This is a local typography-flow correction, not a visual redesign, content rewrite or publication approval.

## Changes
- Removed the forced break from “I research, design and build AI products.” The existing root-relative `clamp(1.875rem, 3vw, 2.5rem)` remains; no JavaScript fitting, `nowrap`, clipped overflow, or unreadably small phone text was introduced.
- Removed analogous presentational breaks from the two lower Home headings, the research-feature heading, the shared About/Story opening, and the research-case title and section headings.
- Let “Pre-tuning baseline” and “Selected configuration” wrap by available cell width; removed an obsolete mobile rule targeting the deleted research-title break.
- Retained logical metadata breaks in contact details, role/organization and experience context. Exact research data, authorship, submission status, recommendation quotes and all archive records remain unchanged.

## Red/green and regression evidence
- First test reproduced a forced two-line hero at 768, 1024, 1440 and 1920px. After the hero change it passed with one rendered line at every tested width.
- Second test reproduced presentation breaks across Home, About, Story and the research case; it passed after the related corrections.
- Four responsive-copy tests now cover dynamic resizing, both themes, ordinary and enlarged Chrome default-font preferences, and JavaScript-disabled reading.
- All 22 targeted browser tests passed: responsive copy, story, research case, research feature, visual project previews and navigation content.
- Production build, Astro diagnostics across 97 files, standalone TypeScript, ESLint, formatting and diff-whitespace checks passed. Existing empty post/page-directory loader notices remain.
- Mechanical detector returned no findings on the final homepage, research case and component directory. Data and package-policy files were unchanged.

## Manual browser checks
Chrome through the native isolated browser session `responsive-copy`, not a physical phone or Safari test:
- Resized the loaded Home page without reload at 320, 390, 600, 768, 1024, 1440 and 1920px. Observed 3, 2, 1, 1, 1, 1 and 1 rendered statement lines respectively. Font sizes responded from 30 to 40px, preserving readable phone wrapping. No horizontal document overflow.
- Inspected Home in light and dark at desktop and phone sizes. Full-image model commentary falsely inferred a color-change line break; the rendered text Range and a magnified hero crop confirmed the blue words share the same desktop baseline.
- Opened the phone Menu, verified all six links, followed About, and inspected About at 390 and 1440px.
- Inspected the research case at 390 and 1440px. Followed its evidence anchor, confirmed the title clears the sticky header, and inspected the 327px-wide table with complete labels and numeric cells.
- Normal continuation below a viewport edge was not treated as clipped page content.

Screenshots and measured resize observations: `.impeccable/review/responsive-copy/`.

## Final independent review
Reviewer `sa-0-c3a61267` returned **ship** for this bounded correction, with no material fixes. Magnified pixels confirmed the neutral and cobalt desktop text share one baseline. Documenter `sa-1-7e061be8` confirmed no shared-system change is required; its one dead-rule cleanup (`.product-thesis br`) was removed, followed by another successful production build and all four responsive-copy tests. Existing DESIGN.md and its sidecar remain unchanged.

Local production preview remains http://127.0.0.1:4325/. No commit, push or publication.
