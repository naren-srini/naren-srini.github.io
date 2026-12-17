---
name: Naren Srini — Research Gallery
description: An editorial research gallery with lilac exhibits, forest ink, chartreuse research fields and contrasting self-hosted type.
colors:
  ground: "#f9f8f2"
  surface: "#fffef9"
  ink: "#19392e"
  muted: "#52645a"
  rule: "#bcc8bc"
  accent: "#245b42"
  accent-ink: "#fffef9"
  soft: "#ecf0e2"
  feature-ground: "#1e4535"
  feature-ink: "#fcfff0"
  feature-muted: "#d3dfce"
  feature-rule: "#729582"
  alert: "#845017"
  ground-dark: "#15241e"
  surface-dark: "#1d3026"
  ink-dark: "#f2f4e8"
  muted-dark: "#bdcbb9"
  rule-dark: "#4a6251"
  accent-dark: "#d9eca7"
  accent-ink-dark: "#183827"
  soft-dark: "#253b2d"
  feature-ground-dark: "#203e30"
  alert-dark: "#f2cf91"
  lilac: "#d9d3f0"
  exhibit-ink: "#203d31"
  exhibit-muted: "#46594c"
  exhibit-rule: "#a29bb6"
  art-ink: "#24513a"
  art-caption: "#425c49"
  chartreuse: "#e6f09b"
  research-muted: "#4b5a36"
  research-rule: "#a5b475"
  sage: "#dfe9db"
  parchment: "#ede7d4"
typography:
  display:
    fontFamily: '"Bricolage Grotesque", sans-serif'
    fontSize: "clamp(4rem, 8vw, 6rem)"
    fontWeight: 600
    lineHeight: 0.96
    letterSpacing: "-0.04em"
  display-reading:
    fontFamily: '"Bricolage Grotesque", sans-serif'
    fontSize: "clamp(2.75rem, 5.6vw, 5.25rem)"
    fontWeight: 600
    lineHeight: 1.03
    letterSpacing: "-0.035em"
  headline:
    fontFamily: '"Bricolage Grotesque", sans-serif'
    fontSize: "clamp(2rem, 3.8vw, 3.3rem)"
    fontWeight: 600
    lineHeight: 1.1
  title:
    fontFamily: '"Bricolage Grotesque", sans-serif'
    fontSize: "clamp(1.45rem, 2.4vw, 2.1rem)"
    fontWeight: 600
    lineHeight: 1.18
  thesis:
    fontFamily: '"Bricolage Grotesque", sans-serif'
    fontSize: "clamp(1.55rem, 2.9vw, 2.5rem)"
    fontWeight: 600
    lineHeight: 1.15
  wordmark:
    fontFamily: '"Bricolage Grotesque", sans-serif'
    fontSize: "1.25rem"
    fontWeight: 650
    lineHeight: 1.7
  body:
    fontFamily: '"Figtree Variable", sans-serif'
    fontSize: "1.0625rem"
    fontWeight: 400
    lineHeight: 1.7
  body-reading:
    fontFamily: '"Figtree Variable", sans-serif'
    fontSize: "1.125rem"
    fontWeight: 400
    lineHeight: 1.85
  action:
    fontFamily: '"Figtree Variable", sans-serif'
    fontSize: "1rem"
    fontWeight: 550
    lineHeight: 1.7
  label:
    fontFamily: '"Figtree Variable", sans-serif'
    fontSize: "0.9375rem"
    fontWeight: 400
    lineHeight: 1.65
  caption:
    fontFamily: '"Figtree Variable", sans-serif'
    fontSize: "0.8125rem"
    fontWeight: 400
    lineHeight: 1.6
  quote:
    fontFamily: '"Literata", serif'
    fontSize: "clamp(1.3rem, 2vw, 1.7rem)"
    fontWeight: 400
    lineHeight: 1.6
  data:
    fontFamily: '"JetBrains Mono Variable", monospace'
    fontSize: "0.9375rem"
    fontWeight: 400
    lineHeight: 1.5
rounded:
  control: "4px"
  inherited-control: "6px"
  dialog: "24px"
  circular: "50%"
spacing:
  gutter: "clamp(24px, 5vw, 72px)"
  phone-gutter: "24px"
  compact: "16px"
  content: "24px"
  panel: "32px"
  section-gap: "48px"
  reading-gap: "64px"
  section: "74px"
components:
  button-primary:
    backgroundColor: "{colors.accent}"
    textColor: "{colors.accent-ink}"
    rounded: "{rounded.control}"
    padding: "13px 22px"
  text-action:
    textColor: "{colors.ink}"
    typography: "{typography.action}"
  navigation:
    textColor: "{colors.ink}"
    typography: "{typography.label}"
  search-field:
    backgroundColor: "{colors.ground}"
    textColor: "{colors.ink}"
    rounded: "{rounded.inherited-control}"
  exhibit:
    backgroundColor: "{colors.lilac}"
    textColor: "{colors.exhibit-ink}"
  research-field:
    backgroundColor: "{colors.chartreuse}"
    textColor: "{colors.exhibit-ink}"
  product-dialog:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.dialog}"
---

# Design System: Naren Srini — Research Gallery

## Overview

**Creative North Star: "Research Gallery"**

The portfolio treats research-to-production engineering as work to inspect, not a grid of interchangeable feature cards. Sculptural original SVG exhibits meet precise contribution records, broad color fields and open editorial reading. Bricolage Grotesque gives the identity and headings character; Figtree carries sustained reading; Literata changes the voice of quotations and reflective notes.

Warm paper and forest ink make room for lilac, sage, parchment and chartreuse. Dark mode changes the reading ground to forest, while the intentionally light artwork fields retain dark local ink. Native controls, ordinary links and quiet rules keep the visual system from obscuring the evidence.

**Key Characteristics:**
- Contrasting self-hosted display, reading and serif voices.
- Original conceptual SVG exhibits, not screenshots or production-architecture claims.
- Open records, asymmetric exhibit arrangements and broad flat color fields.
- Finite artwork motion and once-only scroll arrivals, never a moving reading backdrop.
- Native navigation, visible focus, system-aware themes and readable no-JavaScript fallback.

This handbook replaces the Studio Index visual direction for this isolated local candidate. `src/styles/research-gallery.css` is the final visual authority over inherited component styles. Product truth and canonical page ownership live in `PRODUCT.md` and `docs/research-gallery-content-architecture.md`; Home's composition lives in `.impeccable/surfaces/home.md`. The implementation is not published.

## Colors

### Primary

Forest accent and paired inverse text identify actions, selection, caret and keyboard focus. Dark mode uses the pale accent against deep forest. Semantic light/dark roles in frontmatter correspond to the final CSS custom properties, not the superseded blue system.

### Secondary

Lilac carries the opening and Advisor exhibit; sage supports Group Benefits; parchment supports VOICE Bot; chartreuse identifies the research invitation. These are authored exhibit fields, not interchangeable status colors. Their local ink, muted text and rules remain dark in both themes.

### Neutral and status

Paper/surface/ink/muted/rule/soft roles support continuous reading. The retained explorer uses textual decision labels plus accent, alert or ink; amber is a status exception, not a decorative second accent.

**The Local Ink Rule.** A colored field defines its own foreground variables; never allow a dark-theme link to inherit pale global ink onto chartreuse or lilac.

**The Readable State Rule.** Keep explicit textual and native/ARIA state alongside color; require at least 4.5:1 for body text and 3:1 for large text in each actual foreground/background context.

## Typography

**Display Font:** Bricolage Grotesque, self-hosted variable TTF.
**Body Font:** Figtree Variable, the existing self-hosted reading and interface family.
**Serif Font:** Literata, self-hosted variable TTF, for attributed quotations and reflective notes.
**Data Font:** JetBrains Mono Variable, the existing technical-data family.

Display stops at (6rem). Home's identity uses the display role, changing to (3.2rem–5rem) below (800px) and (3.8rem–5.5rem) below (600px). The phone thesis is (1.875rem). Shared headings use the headline/title roles; product/career/archive headings retain content-specific fluid ranges. Body text is generally (1.0625rem–1.125rem), with (0.9375rem) supporting metadata and smaller artwork captions, not smaller body copy. Long-form prose generally targets (65–74ch); brief invitations and annotations are deliberately shorter.

**The Three Voices Rule.** Let display, reading and reflective text do different jobs; do not apply the serif to controls or the display face to long paragraphs.

**The Reader Size Rule.** Preserve rem-based reading and natural wrapping. Do not fix the root size, shrink text to defeat a geometry test, or prevent professional-profile source links from wrapping at enlarged reader settings.

## Layout

A shared outer maximum of (1400px), fluid (24px–72px) gutters and ordinary document flow support open reading. Broad sections use (74px) vertical padding, reduced to (48px) on compact layouts. Shared page openings pair the heading with a summary and stack below (800px). Header, records and rules follow the same container.

Home is a complete, continuous personal introduction: broader research/design/engineering identity, approved About me biography, four source-grounded recent roles, a distinct research highlight and direct LinkedIn/GitHub actions. Its primary action starts reading at the local About section. The repeated Experience/Research/Connect section-link row is removed; existing native section fragments remain valid. Open biography/career columns stack on phones, and the career introduction stays alongside its records on tall desktop windows. Complete chronology and deeper practice remain optional. The primary action precedes conceptual art.

Work owns “Product contributions” and the three equally weighted product exhibits, followed by its engineering themes and archive. Its three product columns become horizontal exhibits on tablets and one column on phones. Wide conceptual figures remain bounded by their real host column. `src/styles/home.css` owns the Home-only composition without changing shared record pages.

The five-link masthead remains sticky and solid, with (76px) desktop and (64px) phone minimum rows. The separate name/wordmark is the only Home link. The inherited phone disclosure activates at (760px); system appearance and search remain utilities. No-JavaScript navigation remains available. Native fragments clear the masthead; page changes remain full-document navigation.

## Elevation & Depth

Editorial content is flat: whitespace, real rules and contrasting fields establish hierarchy. No glass, gradient text, hard offset shadows or resting floating cards. The retained native product dialog alone uses its established scrim and soft elevation to distinguish modality.

The gallery's motion vocabulary is finite: conceptual artwork automatically animates once on entering the viewport (4.2s), with no play/replay control. Selected below-fold composition headings, research fields and Home's career section reveal once (720ms, opacity .55→1, 18px rise); text is never hidden while waiting for JavaScript. Native page arrivals fade/rise at most (8px) while keeping the masthead steady; outgoing/incoming durations are (220ms)/(260ms), with a (40ms) incoming delay. Reduced motion bypasses animations, smooth scrolling and native cross-document transitions. Hidden documents settle active effects. There is no Lenis import, wheel interception or infinite ambient loop in this candidate.

**The Finite Gesture Rule.** Animate an explanation or an arrival once; never keep moving behind reading or hide core content until animation succeeds.

## Shapes

Exhibit fields and editorial records have square edges. Functional primary controls use (4px) corners; inherited native control groupings retain their observed component corners. Dialogs retain (24px) corners and circular close controls. Original SVG arcs, orbits and loops are the signature visual language, not icon-heading-text scaffolds or section-number decoration.

## Components

### Actions

Primary actions use forest/pale-accent roles, inverse text, (13px 22px) padding and a (48px) minimum height. Hover changes brightness without lift. Text actions are underlined, at least (44px) high, with a restrained inline arrow. Keyboard focus is a (2px) accent outline with (5px) offset. Conceptual artwork is always visible and automatic; it has no playback UI.

### Navigation and utilities

Keep Work, Research, Experience, About and Connect in the same order, with the separate wordmark linking Home. Current page/ancestor is explicit through `aria-current`. Phone Menu, Escape/resize recovery, useful record indexes, Search and the native Dark mode checkbox retain their actual controllers. Do not repeat primary destinations as breadcrumbs, footer indexes or body CTAs. Supplemental navigation includes only destinations not already linked in the page; the footer wraps its remaining archive links without reserving empty grid columns. Search's section directory and 404 recovery links are intentional exceptions, as are modal actions whose background header is inert. Do not turn the appearance control into a fake select in documentation previews.

Experience's career index sticks below the measured masthead: a side rail from (62.5em) in windows at least (30em) tall, a horizontally scrollable strip on smaller screens. Native fragment targets clear both stacked bars using the measured index height. Active-role detection uses the remaining readable area, while manual index interaction retains priority. Very short windows use an in-flow index so it cannot consume the reading viewport.

### Gallery exhibit

`GalleryArt.astro` and `ProjectVisual.astro` render the original SVGs with descriptive accessible names, without captions announcing that they are illustrations. `GalleryExhibit.astro` pairs a named product with context, a source-backed contribution summary and a single normal full-page title link, without repeated image or “Read contribution” links. Work owns the product gallery and explicitly enables its optional “Quick view” links; Home contains no product exhibits or product dialogs. A quick view enhances an ordinary destination rather than making it inaccessible without JavaScript. The artwork does not depict internal production architecture.

### Reading records and disclosures

Research, career, project and credential records use open headings and quiet rules. Full abstracts, original role descriptions and attributed recommendations retain their source text. The public biography in `src/lib/editorial.ts` uses all three user-reapproved original paragraphs; recent role summaries retain source-backed technical detail. `ProfileRecommendations.astro` adds two verbatim excerpts and their original name, date and relationship after the experience section on Home and beneath the biography on About. Home uses a separate two-column Recommendations section, stacked at tablet and phone widths; the About component retains its inline heading. Quiet rules, serif quote text and smaller attribution distinguish the voices without adding cards; one link leads to the full recommendation archive. Original data records remain unchanged. Native `details`/`summary` provides progressive disclosure without manufacturing an exclusive accordion. Record-level typography can differ from the shared ramp where the actual content requires it; a detector advisory is not permission to shrink a heading.

### Research interaction

Native scenario/policy radio choices and a history range expose the synthetic policy model. Its visible decision/reason and reset remain functional. The colored research invitation is not the explorer itself and must not imply live-model behavior, real thresholds or generalized research results.

### Product dialog

Native modal behavior, keyboard focus containment/return, Escape priority, scroll-lock cleanup and full-page navigation remain mandatory. Surface, text and borders use current palette roles; the (760px) maximum width, scrollable content and phone margins belong to the inherited dialog component. Its shadow is not a reusable editorial treatment.

### Search and recovery

Real Pagefind search is paired with an always-readable section directory and a useful no-results state. The branded 404 offers actual Home, Work and Search links. The Contact alias uses static HTML meta refresh and an ordinary fallback link; Story remains a readable legacy document with About as its canonical owner and real links to that owner's profile/education. Neither is a claimed HTTP redirect service.

## Do's and Don'ts

### Do:
- **Do** retain dark local ink on the intentionally light exhibit fields in both themes.
- **Do** keep research status, team attribution and result scope clear. Explain the demo's limits once at the demo; do not add obvious-art captions or repetitive provenance narration.
- **Do** preserve exact records and their canonical owners while varying editorial composition.
- **Do** keep complete reading, real destinations and native controls available without enhancement.
- **Do** test whole-word text bounds, focus, motion preferences and narrow-width reflow.

### Don't:
- **Don't** blend the discarded blue Studio Index world back into this gallery.
- **Don't** invent product metrics, internal architecture, acceptance status or availability.
- **Don't** replace semantic records with a wall of same-size cards or a hero-metric template.
- **Don't** use endless motion, scroll hijacking, decorative glass, gradient text or hard offset shadows.
- **Don't** treat an automated lab pass as editorial acceptance, hiring evidence or WCAG certification.
