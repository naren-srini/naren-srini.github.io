# Hiring-reader copy cleanup

## Scope and before → after

- `PersonalStory.astro`: deleted the entire **More about my background.** aside, its source lookup and unused experience import. The removed paragraphs were:
  - “Explore my career record for responsibilities, dates and role-specific outcomes. For an external record, see Professional experience.”
  - “My full professional background and education are available in my profile.”
  - After: no replacement paragraph, source aside, hidden duplicate link or new browsing explanation. About proceeds from the handover/research action directly to the existing native **Full professional profile** disclosure. The legacy Story route keeps **Back to work**.
- `about.astro`: removed “These skills and technologies reflect my work across engineering roles, without inferred proficiency ratings.” The Technical practice heading, skills, technologies disclosure and contextual career-evidence link remain.
- `index.astro`: removed only the closing slogan “Start with a problem worth understanding.” The actual role invitation, Discuss a role action and GitHub action remain. The approved homepage bio is unchanged verbatim.

## Hiring-reader pass: Home → About → Work

Home retains the approved personal positioning, named product contributions, research evidence, engineering background and role invitation. About retains the first-person product perspective and the career chapters that substantiate it; it no longer interrupts those chapters with instructions to consult records already available in navigation and the disclosure. Work remains the existing named-products/engineering-overviews destination, with no edits to its content or controls.

Preserved: complete biography/focus/background records; native optional profile and working profile-fragment expansion; both education records including dates, degrees, grades and activities; all 13 career records, responsibilities, paragraphs, bullets, technologies and outcomes; source links on the actual records; ordered global navigation; contextual research and skills-to-experience links; product/team attribution and role-versus-product boundaries; all research abstracts, quotes, status and metric qualifications. No data, research component, control, CSS or DeliveryJourney changes were made by this worker.

## Regression evidence

Server used exclusively: `http://127.0.0.1:4326`.

TDD: the new omission regression first failed on Home's closing slogan and the rejected aside on both About and Story. The full-record preservation regression passed before source edits after correcting an initial test selector to the existing Work preview attribute. The omission regression passed after deletion.

Final command:

```sh
PORTFOLIO_URL=http://127.0.0.1:4326 PYTHONPATH=tests \
  /Users/srinnar/.hermes/tools/frontend-playwright/bin/python -m unittest \
  test_hiring_copy_cleanup test_story test_hiring_continuity -v
```

Result: **10 tests passed**. This includes actual Home → About → Work → Experience navigation with and without JavaScript; exact approved bio; all profile paragraphs, education details and career data rendered; native disclosure/fragment access without JavaScript; enlarged expanded-profile reflow at 320/768/1440px; story reflow in both themes; and retained research population/collaboration/submission safeguards.

Owned test migrations only: replace expectations for deleted aside links with checks at the actual profile and career-navigation targets. The story is now 831 rendered words; lower the old 850-word floor to 800 rather than retain or invent filler. Named evidence checks and the upper bound remain intact. Parent owns the editorial-link fixture migration.

Visual checks: Home closing invitation at 1440px/light and About handover → profile transition at 390px/dark were captured and inspected. Both had zero document overflow and no page errors. Captures: `/Users/srinnar/.hermes/cache/scratch/hiring-reader-cleanup/home-close-desktop-light.png` and `about-profile-phone-dark.png` in the same directory. The profile summary is clear without a replacement explanatory paragraph.

No build, install, Git, remote or publication operations were performed.

## Read-only candidates for the parent

These were not edited; they are bounded follow-up candidates, not a request for a broad rewrite:

- `src/pages/experience.astro`, page-opening paragraph: “These roles show the technical work, decisions and outcomes along the way.” Merely announces the immediately following record. The preceding career sentence carries personal substance. Keep the separate overlapping-appointments explanation and reported-outcomes/non-benchmark qualification.
- `src/pages/404.astro`, paragraph: “Browse selected work to continue.” Repeats the adjacent **Return to selected work** action. Keep the actual recovery link.
- `src/layouts/PortfolioLayout.astro`, shared footer: “Static by design. Built with Astro.” Describes site construction rather than Naren's work or fit; visible on the Home closing screenshot. The identity tagline is a separate brand choice, not equivalent to redundant browsing instructions.

The Work intro accurately promises engineering overviews; keep that scope rather than advertising case studies. Search's no-JavaScript recovery, Research's submission/population boundaries and the Projects archive's historical-scope qualification serve real comprehension/factual purposes and are not proposed as filler removals.
