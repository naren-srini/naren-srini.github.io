---
name: Naren Srini
description: A bold editorial engineering monograph in two system-aware themes.
colors:
  ground: "#f5f2ea"
  ink: "#242923"
  muted: "#5e675d"
  rule: "#c3c9bc"
  plate: "#e6eadf"
  accent: "#a73a20"
  accent-ink: "#fff8ee"
  ground-dark: "#1d231e"
  ink-dark: "#f0f0e7"
  muted-dark: "#bbc4b7"
  rule-dark: "#4c594e"
  plate-dark: "#29342a"
  accent-dark: "#ee9677"
  accent-ink-dark: "#1d231e"
typography:
  display:
    fontFamily: '"Archivo Variable", sans-serif'
    fontSize: "clamp(46px,6.4vw,88px)"
    fontWeight: 620
    lineHeight: 1.07
    letterSpacing: "-.035em"
  display-page:
    fontFamily: '"Archivo Variable", sans-serif'
    fontSize: "clamp(44px,6vw,76px)"
    fontWeight: 650
    lineHeight: 1.07
    letterSpacing: "-.035em"
  headline:
    fontFamily: '"Archivo Variable", sans-serif'
    fontSize: "42px"
    fontWeight: 650
    lineHeight: 1.07
    letterSpacing: "-.035em"
  title:
    fontFamily: '"Archivo Variable", sans-serif'
    fontSize: "29px"
    fontWeight: 650
    lineHeight: 1.07
    letterSpacing: "-.035em"
  title-reading:
    fontFamily: '"Archivo Variable", sans-serif'
    fontSize: "31px"
    fontWeight: 650
    lineHeight: 1.07
    letterSpacing: "-.035em"
  body:
    fontFamily: '"Manrope Variable", sans-serif'
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.7
  body-reading:
    fontFamily: '"Manrope Variable", sans-serif'
    fontSize: "17px"
    fontWeight: 400
    lineHeight: 1.85
  label:
    fontFamily: '"Manrope Variable", sans-serif'
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.7
  label-technical:
    fontFamily: '"JetBrains Mono Variable", monospace'
    fontSize: "12px"
    fontWeight: 400
    lineHeight: 1.6
rounded:
  square: "0"
spacing:
  content-gutter: "clamp(22px,5vw,80px)"
  inline-gap: "16px"
  content-gap: "30px"
  reading-gap: "70px"
  paragraph-gap: "24px"
  section-block: "72px"
  section-block-mobile: "48px"
components:
  button-search:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.ground}"
    rounded: "{rounded.square}"
    padding: "12px 24px"
    typography: "{typography.body}"
  button-focus:
    backgroundColor: "transparent"
    textColor: "{colors.ink}"
    rounded: "{rounded.square}"
    padding: "8px 15px"
  button-focus-selected:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.ground}"
    rounded: "{rounded.square}"
    padding: "8px 15px"
  input-search:
    backgroundColor: "{colors.ground}"
    textColor: "{colors.ink}"
    rounded: "{rounded.square}"
    padding: "14px 18px"
    width: "100%"
    typography: "{typography.body}"
  select-theme:
    backgroundColor: "{colors.ground}"
    textColor: "{colors.ink}"
    rounded: "{rounded.square}"
    padding: "5px 22px 5px 8px"
  navigation:
    textColor: "{colors.ink}"
    typography: "{typography.label}"
  link-arrow:
    textColor: "{colors.ink}"
    typography: "{typography.label}"
    padding: "10px 0"
  work-row:
    textColor: "{colors.ink}"
    padding: "30px 0"
  work-row-hover:
    backgroundColor: "{colors.plate}"
    textColor: "{colors.ink}"
    padding: "30px 0"
  archive-career-row:
    textColor: "{colors.ink}"
    padding: "36px 0 44px"
  archive-disclosure:
    textColor: "{colors.ink}"
    padding: "12px 0"
    typography: "{typography.label}"
  publication-status:
    textColor: "{colors.accent}"
  quotation-row:
    textColor: "{colors.ink}"
    padding: "32px 0"
  credential-expired:
    textColor: "{colors.accent}"
  section-navigation:
    textColor: "{colors.ink}"
    padding: "20px 0"
  research-plate:
    backgroundColor: "{colors.plate}"
    textColor: "{colors.ink}"
    rounded: "{rounded.square}"
    padding: "28px"
---

# Design System: Naren Srini

## Overview

**Creative North Star: "Research → Systems monograph"**

A bold editorial engineering monograph: warm mineral paper, green-black ink and muted vermilion carry large, flush-left grotesque headings. Readable sans-serif text and restrained technical monospace make the typography do the organizing rather than a generic card grid. The name remains Naren Srini.

The material is flat and print-like: wide plates, precise rules, open lists and deliberate whitespace. Light and dark are parallel treatments of the same roles, not separate identities. The reusable system is extracted from the built portfolio; homepage composition and content commitments remain in PRODUCT.md and the surface brief.

**Key Characteristics:**
- Warm mineral surfaces with one vermilion accent family.
- Self-hosted grotesque display, readable sans body and technical monospace.
- Wide, square-edged plates and rule-separated editorial lists.
- System-aware themes with an explicit appearance override.
- Sparse state motion and visible keyboard focus.

## Colors

Warm paper and green-tinted neutrals support a single mineral-red accent; dark mode substitutes green-black ground, pale ink and a softer warm accent.

### Primary
- **Muted Vermilion** (`accent`): heading emphasis, link hover, diagram selection, focus outlines and text selection.
- **Soft Vermilion** (`accent-dark`): the equivalent accent in dark mode, not an additional accent on the same surface.
- **Warm Inverse Ink** (`accent-ink`, `accent-ink-dark`): text on accent fills, including selected diagram nodes and text selection.

### Neutral
- **Mineral Paper / Green-Black Ground** (`ground`, `ground-dark`): page and field backgrounds; inverse text on ink-filled controls.
- **Green-Black Ink / Pale Mineral Ink** (`ink`, `ink-dark`): primary text, selected controls and diagram outlines.
- **Sage Text / Pale Sage Text** (`muted`, `muted-dark`): secondary descriptions, technical metadata and captions.
- **Sage Rule / Deep Sage Rule** (`rule`, `rule-dark`): hairline divisions, field borders and diagram wires.
- **Mineral Plate / Deep Green Plate** (`plate`, `plate-dark`): explanatory figure surface and work-row hover.

### Named Rules
**The Paired Roles Rule.** Switch the full semantic palette together; dark mode retains the same hierarchy and component assignments.

**The Accent Has a Job Rule.** Use the accent for emphasis and state already present in the build, not as another decorative surface color.

## Typography

**Display Font:** Archivo Variable, with sans-serif fallback.
**Body Font:** Manrope Variable, with sans-serif fallback.
**Label/Mono Font:** JetBrains Mono Variable, with monospace fallback, for technical metadata and code.

**Character:** Compressed heading rhythm and negative tracking give the editorial voice its weight; generous body leading keeps technical explanations calm. All three families are self-hosted through the layout's font imports. Sizes are observed roles, not an invented modular ratio.

### Hierarchy
- **Display** (`display`): homepage heading; below the narrow breakpoint its fluid size becomes a fixed 46px.
- **Page display** (`display-page`): work, about and search openings; a fixed 44px at the narrow breakpoint.
- **Headline** (`headline`): section headings, reduced to 34px on narrow screens. The larger positioning statement separately uses `clamp(34px,4vw,52px)`.
- **Title** (`title`): linked work titles, reduced to 28px on narrow screens. Figure-aside titles use 26px, then 24px, with -.025em tracking.
- **Reading title** (`title-reading`): prose subheadings.
- **Body** (`body`): base reading and controls. Work-row descriptions use 15px; explanatory aside copy uses 14px.
- **Reading body** (`body-reading`): long-form content, constrained to 72ch; reduced to 16px at the reading breakpoint. Supporting prose elsewhere is constrained to 65ch.
- **Label** (`label`): navigation and text actions; normal case, without invented uppercase tracking.
- **Technical label** (`label-technical`): work subtitles and code-adjacent metadata. It is not a reusable decorative eyebrow style.

### Named Rules
**The Three Voices Rule.** Archivo carries headings, Manrope carries reading and interaction, and JetBrains Mono carries technical information.

## Layout

The shared container is centered, with a maximum outer width of 1360px and the fluid `content-gutter` on each side. Heading and section rules share its left edge. The spacing entries are extracted repeated dimensions, not a new scale requiring every local value to be a multiple.

Wide work lists use three tracks (`1.25fr 1.25fr .6fr`) and the `content-gap`. At 900px and below, they use two tracks (`1.2fr 1fr`) and a 20px gap; trailing work metadata is hidden. At 620px and below, rows become single-column with a 15px gap and 24px block padding. Sections change from `section-block` to `section-block-mobile`.

Explanatory figures use a broad plate beside a narrow explanatory column (`minmax(0,2.4fr) minmax(220px,1fr)`), a 30px gap, then a `1.9fr` / minimum-190px split and 22px gap at 900px. At 620px they stack, preserving reading order. Plate padding steps from 28px to 20px to 17px; its minimum height changes from 315px to 245px at the narrow breakpoint. These are the built figure's responsive values, not defaults for every container.

Reading surfaces pair a 220px metadata rail with flexible prose and the `reading-gap`. At 760px and below, the rail moves above the prose and the gap becomes 34px; definition-list label/value pairs are grouped and arranged in an auto-fit grid with minimum 140px tracks and 18px / 24px gaps. Search content is constrained to 850px, with its input/action row stacking at 620px.

Header navigation uses a 28px gap, then 18px at 900px. At 620px the header wraps and navigation takes its own full-width row; the native appearance selector stays beside the wordmark. The appearance label is visually hidden at 900px, but the selector retains its accessible name. Opening context stacks at the same breakpoint so the role and employer retain phrase-level wrapping. The primary work link sits in the opening, ahead of the figure.

Archive reading rails extend the existing reading layout, without replacing its dimensions: career entries pair a 240px context rail with flexible prose and a 50px gap; projects and volunteering pair a 220px rail with prose and a 60px gap. Entry prose is capped at 76ch. At 760px and below these rows stack, with the context remaining before the body and its date, organization, location and engagement metadata wrapping together. Career rows use 26px / 34px block padding at that breakpoint; project rails retain their 34px / 40px block padding. Dates stay attached to their own entry rather than becoming a detached timeline or computed tenure total.

Quotation rows use a 260px attribution rail, a 50px gap and a 72ch quotation measure; at 760px and below they stack with a 20px gap. Credential rows use a 1.6fr / 1fr split and a 35px gap, collapsing to one column with a 12px gap at 620px. These are archive-pattern dimensions, not replacements for the incumbent reading rail.

The expanded shared header moves navigation to its own full-width row at 1100px, keeping the appearance control with the identity above it; existing smaller-screen rules still apply. In-page indexes and the secondary footer index wrap naturally rather than using a hidden menu. The footer index is capped at 440px with 12px / 24px gaps.

## Elevation & Depth

The build has no box shadows. Depth comes from the plate tone, thin boundaries, typographic hierarchy and empty space. Selected focus controls invert ink and ground; hover places a tonal surface behind a work row rather than lifting it.

### Named Rules
**The Rule and Tone Rule.** Separate editorial material with hairline rules and semantic surface tones, preserving the flat monograph character.

## Shapes

Square corners are explicit on buttons, search fields and the appearance selector. Plates and list rows remain rectangular; rules and borders are generally 1px. The figure's circles are meaningful nodes in its explanatory diagram, not a general pill or rounded-card vocabulary. Arrow and identity marks are inline SVG, not font glyph icons.

## Components

### Buttons
Restrained functional controls, not large promotional blocks.
- **Search action:** ink-filled, ground-colored text, square corners, `button-search` padding and a 1px ink border. No bespoke hover or active animation is defined in the source.
- **Focus control:** transparent, ink text, 1px rule border, square corners, `button-focus` padding and a minimum 42px height. Hover changes the border to accent.
- **Selected focus control:** ink fill and border with ground text; selection is represented by `aria-pressed` in the actual interactive component. Hover still changes the border to accent.
- **Focus:** the shared visible outline is 2px accent with a 5px offset. No new transition or shadow is implied.

### Inputs / Fields
Native controls in the same mineral material.
- **Search:** full-width field with a 1px rule border, ground background, ink text, square corners and `input-search` padding. Placeholder uses muted text; caret uses accent.
- **Appearance:** native select with a 1px rule border, ground background, 12px type and `select-theme` padding. Options are System, Light and Dark.
- **States:** shared keyboard outline; no custom error or disabled variants are established.

### Navigation
Light, text-only navigation in Manrope. Links inherit ink, hover to accent and underline the current page through `aria-current="page"`. Desktop alignment is right of the identity mark; narrow-screen links redistribute across a second row. The skip link appears on focus, inverting ink and ground.

### Arrow Links
Inline text actions have a 1px ink bottom rule, `link-arrow` padding, a 16px gap and an 18px inline SVG arrow. Hover changes text and the bottom rule to accent. Ordinary prose and source links retain underlines with a .25em underline offset.

### Work Rows
An editorial list item, not a floating card. Full-row links carry the responsive grid, title, technical subtitle, explanatory body and optional trailing context. A 1px rule closes each row; hover changes the background to plate and the heading to accent, keeping description text ink. Keyboard focus uses the shared outline.

### Research Plate
A broad explanatory figure with plate fill, rule border and responsive padding. Its SVG uses rule-colored connectors, ground-filled / ink-outlined nodes and accent-filled active nodes with inverse text. The circle diameter comes from the illustration, not a reusable shape token. Focus controls progressively appear when their script initializes; core figure and source-summary links remain readable without that enhancement.

The node fill transition is `180ms ease-out`; there is no hover movement or entry choreography. Smooth anchor scrolling is disabled for reduced motion, and the reduced-motion media query disables animations and transitions. At 620px and below, figure labels use 38px SVG-space lettering with 82-unit-radius nodes, preserving at least 12px rendered labels at tested narrow widths. Plate headings stack at 12px. These are diagram-specific adaptations, not new global typography roles.

### Archive Reading Rails and Grouped Dates
Rule-separated entries keep context beside the work, not inside floating cards. The career variant uses `archive-career-row` padding and a top rule; project and volunteering variants use 34px / 40px block padding and the same top-rule material. Context is muted, with the career organization emphasized in ink; dates belong to the same context group. On narrow screens the group precedes the title and summary. Source notes explain provenance and preserve overlapping dates without inventing duration totals.

### Native Archive Disclosures
Progressive disclosure uses semantic `details` / `summary`, not a scripted accordion. The summary uses `archive-disclosure` padding, underlined text with a 4px offset, a pointer cursor and an accent-colored native marker. It retains native keyboard toggling and the shared focus outline. The open body has 14px top padding and generous reading leading. Initial openness is editorial: the first three career entries, the first research abstract and the first eligible volunteering entry open initially; project details and recommendation continuations start closed. Multiple disclosures can remain open, and full content remains in the document without JavaScript.

### Publication Status and Sources
Publication entries use a top rule, 38px / 44px block padding, a title and a wrapping metadata line with 9px / 22px gaps. Status is explicit text in accent with weight 650, alongside venue and date, not a badge shape or a color-only signal. Submission and published work remain distinct; the AAAI item must not imply acceptance. Summaries precede native abstract disclosures. Public-paper and profile-source links follow; when a public paper link is absent, show the absence as text rather than inventing a destination. Shared source-link groups wrap with 16px / 30px gaps.

### Attributed Quotations
The `quotation-row` has a bottom rule and the responsive attribution rail described in Layout. Keep the author's name, professional context, date and working relationship together, adjacent to the semantic `blockquote`. Preserve original paragraph wording; longer quotations reveal their continuation through a native disclosure after the first paragraph. A visible source link follows the quote, outside the blockquote. Attribution is not a decorative quotation mark or an anonymous testimonial card.

### Credential Validity
Credential rows keep title and issuer beside issue date, textual status and any public credential link. A bottom rule and 26px block padding separate records. Expired status uses `credential-expired` accent text and includes the supplied expiry date; the literal status carries meaning without color. Issued and expired are distinct dates, and historical credentials are not silently presented as current. Public links do not expose private credential identifiers.

### Secondary Archive Navigation
In-page section indexes are labeled navigation landmarks using `section-navigation` padding, top and bottom rules and wrapping links with 9px / 22px gaps (12px / 18px at 760px). They target entry anchors or related archive pages. The separate footer landmark is labeled “More to explore” and provides Projects, Community and Learning & credentials paths. Both remain plain text links with existing underline, accent-hover and keyboard-focus behavior; neither introduces tabs, pills or a new navigation identity.

## Do's and Don'ts

### Do:
- **Do** switch all semantic color roles together and retain the explicit System / Light / Dark preference.
- **Do** preserve the three font roles and self-hosted delivery.
- **Do** use shared container alignment, responsive editorial rows and readable prose measures.
- **Do** retain the accent keyboard outline and reduced-motion behavior.
- **Do** use SVG for the existing identity, navigation arrows and explanatory diagram.

### Don't:
- **Don't** replace the confirmed monograph with a generic card grid.
- **Don't** add lifted shadow treatments to the flat rule-and-tone material.