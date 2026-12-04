# Navigation revision: research and decisions

## User feedback takes precedence
The first prototype made visitors switch contexts too often. Work, the career record, projects and personal story lacked a consistent hierarchy. Product previews opened story fragments, the main work action merely scrolled, and employer context competed with the personal identity. This revision addresses those concrete problems without replacing the approved Figtree/cobalt visual identity or deleting the professional archive.

## What the research supports
NN/g recommends visible navigation on large screens, familiar labels, current-location indicators, local navigation for related content, sticky menus on long pages and avoiding gimmicky navigation. A hamburger is a space-saving compromise on small screens, not a reason to hide desktop links.[1]

W3C recommends semantic navigation regions and lists, current-page indication, and the same menu order, wording and destinations across screen sizes.[2] Its breadcrumb technique describes a high-on-page, general-to-specific path with navigable ancestors and an identified current page; breadcrumbs supplement, rather than replace, the global menu.[3]

A small portfolio comparison checked content structure rather than copying biographies. Romain Martinez's retrieved homepage separates experience, education, talks and publications with familiar section headings.[7] Anirudh Agarwal's retrieved site emphasizes an interactive dependency graph and chapter labels.[8] The latter is not adopted as this site's navigation model: the user's explicit preference is predictable page navigation, while interaction belongs inside the work.

Material's own guidance treats dialogs as interruptive and says to use them sparingly; it does not prescribe project browsing in dialogs.[5] Here a user-requested, user-initiated Material-inspired quick view is a product choice, with a normal project page always available. WAI's modal pattern informs contained focus, Escape dismissal, visible close control, meaningful title and return of focus to the invoker.[4]

Astro's current guidance distinguishes native cross-document view transitions from client-side routing. Native transitions can animate an MPA without changing script execution or adding routing JavaScript; client routing would require reinitializing existing interactions.[6] This revision uses native progressive enhancement and ordinary browser navigation, not a new SPA router.

## Information architecture

| Main page | Purpose | Children / supporting pages |
| --- | --- | --- |
| Home | Personal introduction and selected previews | No navigation disguised as project titles |
| Work | Built products and engineering case studies | Product detail pages, engineering summaries, Project archive |
| Research | Publications and research explanations | Safety-signals case study |
| Experience | Complete chronological career record | Individual role anchors |
| About | Personal story, practice, original biography and education | Community, Learning & credentials |
| Contact | Actual public ways to connect | LinkedIn and GitHub; no invented email or form |

Main navigation uses this exact order on desktop and phone. Search and appearance are utilities. Experience is not a hidden child of Work. The existing `/story/` URL stays readable as a legacy alias, but current navigation and search use `/about/`; its canonical URL points there and the alias is excluded from search indexing.

Examples of hierarchy: `Home / Work / Project archive`, `Home / Work / VOICE Bot`, `Home / Research / Safety signals`, `Home / About / Community`. Breadcrumbs represent site ancestry, not a visitor-history back stack.

## Interaction decisions
- The homepage work action opens `/work/`. The personal-story action opens `/about/`.
- Product titles are plain headings. Explore opens the requested product quick view without navigating or changing the background scroll position. A real detail-page URL supports no-JavaScript, modifier-click, bookmarking and explicit full-page reading.
- Product detail copy keeps first-person contribution statements separate from role-wide LinkedIn tools and outcomes. Only the underwriting product has the supplied explicit built-and-handed-over claim. Edit the structured product records to expand the content later.
- The career archive remains complete. Its role index stays local to that page, and the main Experience link remains available from anywhere.
- Page changes use short native fades; anchor movement is smooth and offsets the sticky header. Reduced-motion mode disables these effects. Wheel and touch scrolling remain browser-controlled; no artificial inertia or scroll hijacking is introduced.
- Navigation is usable without JavaScript. Dialog enhancements have normal page fallbacks. Mobile menus retain explicit labels and keyboard operation.

## Verification scope
The implementation is tested in the local production preview before delivery, including desktop/mobile menu order and destinations, active ancestors, breadcrumb return paths, product dialog keyboard behavior, no-JavaScript fallbacks, source completeness and reduced motion. Responsive browser viewports do not constitute physical-device or comprehensive assistive-technology certification. Final executed results are recorded separately.

## Sources

[1] https://www.nngroup.com/articles/menu-design
[2] https://www.w3.org/WAI/tutorials/menus/structure
[3] https://www.w3.org/WAI/WCAG22/Techniques/general/G65
[4] https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal
[5] https://m3.material.io/components/dialogs/guidelines
[6] https://docs.astro.build/en/guides/view-transitions
[7] https://rmartinez.dev
[8] https://ani-tech.vercel.app
