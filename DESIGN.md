---
name: Naren Srini
description: An open research letter in Figtree, cobalt and paired cool-white/navy themes.
colors:
  ground: "#f8fafc"
  surface: "#fff"
  ink: "#142235"
  muted: "#536579"
  rule: "#c8d3e2"
  accent: "#1757dc"
  accent-ink: "#fff"
  soft: "#e9f0fd"
  feature-ground: "#1757dc"
  feature-ink: "#fff"
  feature-muted: "#e0e9ff"
  feature-rule: "#adc5ff"
  alert: "#82500c"
  ground-dark: "#10151d"
  surface-dark: "#192331"
  ink-dark: "#eef3fa"
  muted-dark: "#a8b7cc"
  rule-dark: "#354357"
  accent-dark: "#91b6ff"
  accent-ink-dark: "#101d35"
  soft-dark: "#1d2c43"
  feature-ground-dark: "#123d94"
  alert-dark: "#efc787"
typography:
  display:
    fontFamily: '"Figtree Variable", sans-serif'
    fontSize: "clamp(3rem, 6.4vw, 5.25rem)"
    fontWeight: 650
    lineHeight: 1.04
    letterSpacing: "-0.04em"
  display-reading:
    fontFamily: '"Figtree Variable", sans-serif'
    fontSize: "clamp(2.75rem, 6vw, 4.5rem)"
    fontWeight: 600
    lineHeight: 1.04
    letterSpacing: "-0.035em"
  headline:
    fontFamily: '"Figtree Variable", sans-serif'
    fontSize: "clamp(2rem, 3.8vw, 3rem)"
    fontWeight: 600
    lineHeight: 1.13
    letterSpacing: "-0.035em"
  title:
    fontFamily: '"Figtree Variable", sans-serif'
    fontSize: "1.75rem"
    fontWeight: 600
    lineHeight: 1.13
    letterSpacing: "-0.035em"
  body:
    fontFamily: '"Figtree Variable", sans-serif'
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.75
  body-reading:
    fontFamily: '"Figtree Variable", sans-serif'
    fontSize: "1.0625rem"
    fontWeight: 400
    lineHeight: 1.75
  label:
    fontFamily: '"Figtree Variable", sans-serif'
    fontSize: "0.875rem"
    fontWeight: 400
    lineHeight: 1.75
  label-secondary:
    fontFamily: '"Figtree Variable", sans-serif'
    fontSize: "0.8125rem"
    fontWeight: 400
    lineHeight: 1.75
  data:
    fontFamily: '"JetBrains Mono Variable", monospace'
    fontSize: "0.9375rem"
    fontWeight: 400
    lineHeight: 1.5
rounded:
  control: "6px"
  nested-control: "4px"
  dialog: "24px"
  circular: "50%"
spacing:
  content-gutter: "clamp(24px, 5vw, 72px)"
  field-gap: "8px"
  compact: "16px"
  paragraph: "20px"
  content: "24px"
  roomy: "28px"
  panel: "36px"
  reading-column: "64px"
  wide-column: "70px"
components:
  button-primary:
    backgroundColor: "{colors.accent}"
    textColor: "{colors.accent-ink}"
    rounded: "{rounded.control}"
    padding: "12px 20px"
  button-reset:
    backgroundColor: "transparent"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "8px 14px"
  button-reset-hover:
    backgroundColor: "{colors.soft}"
    textColor: "{colors.ink}"
  lifecycle-field:
    backgroundColor: "{colors.feature-ground}"
    textColor: "{colors.feature-ink}"
    rounded: "{rounded.control}"
  lifecycle-control:
    backgroundColor: "transparent"
    textColor: "{colors.feature-muted}"
    rounded: "{rounded.nested-control}"
    padding: "12px 6px"
  lifecycle-control-selected:
    backgroundColor: "{colors.feature-ink}"
    textColor: "{colors.feature-ground}"
    rounded: "{rounded.nested-control}"
    padding: "12px 6px"
  select-theme:
    backgroundColor: "{colors.ground}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "7px 10px"
  select-policy:
    backgroundColor: "{colors.ground}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "10px 12px"
    width: "100%"
  navigation:
    textColor: "{colors.ink}"
    typography: "{typography.label}"
  text-action:
    textColor: "{colors.ink}"
  tonal-panel:
    backgroundColor: "{colors.soft}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
  product-dialog:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.dialog}"
    width: "calc(100% - 48px)"
  native-disclosure:
    textColor: "{colors.accent}"
    padding: "20px 4px"
---

# Design System: Naren Srini

## Overview

**Creative North Star: "Open research letter"**

Confident personal typography opens into an inspectable body of work. Figtree carries both identity and sustained reading; cobalt identifies emphasis and interaction against cool white or navy, and becomes a section-sized field for the lifecycle. Open indexes, paired heading/prose columns and quiet rules provide structure without making every item a card.

The material is flat, precise and approachable. A saturated cobalt lifecycle field anchors the interaction; soft blue panels collect research and source explanations. Functional controls have gently rounded corners. Light and dark preserve the same hierarchy. Earlier monograph and field-guide identities are superseded, not ingredients to blend back in. Product claims and page sequencing belong in PRODUCT.md and the surface brief, not this handbook.

**Key Characteristics:**
- Cool-white/navy paired themes with a saturated cobalt lifecycle field, cobalt interaction and soft blue supporting panels.
- Self-hosted Figtree for identity, prose and controls; JetBrains Mono for code and data.
- Open, rule-separated records alongside occasional bounded explanatory panels.
- Native controls, visible keyboard focus and readable no-JavaScript content.
- Immediate state updates, sparse local transitions and reduced-motion support.

Extraction scope: PortfolioLayout, the home, story and safety-signals pages, their imported styles and ResearchExplorer. The frontmatter records reused roles; local editorial variations below remain local. The sidecar extends these tokens with preview snippets and behavior metadata; its synthesized tonal ramps are swatch explorations, not additional shipping palette tokens.

## Colors

Cool neutrals carry long reading; one blue family links typographic emphasis, actions and selection. Frontmatter values are normative; names below describe their assignments.

### Primary
- **Cobalt / Pale Cobalt** (`accent`, `accent-dark`): inline emphasis, linked research text, primary actions, and focus/selection outside the lifecycle field.
- **Inverse White / Inverse Navy** (`accent-ink`, `accent-ink-dark`): text on the corresponding accent fill.
- **Cobalt Field / Deep Cobalt Field** (`feature-ground`, `feature-ground-dark`): the section-sized lifecycle background and selected-control text. This is a saturated color field, not a wash; its dark-theme ground stays deep blue rather than following the pale interaction accent.
- **Field White, Field Mist and Field Rule** (`feature-ink`, `feature-muted`, `feature-rule`): shared across both themes. White carries primary field text, selected-control fill, hover borders and local focus; mist carries unselected controls and output copy; the pale rule separates controls from the reading panel. Text selection inverts to field ground on white.

### Secondary
- **Amber / Pale Amber** (`alert`, `alert-dark`): the illustrative Block decision and existing expired-credential status. This is a semantic exception, not a second decorative brand accent; status remains explicit text.

### Neutral
- **Cool White / Night Navy** (`ground`, `ground-dark`): page and native-select grounds.
- **White Surface / Slate Surface** (`surface`, `surface-dark`): the explorer and bounded reading surfaces.
- **Navy Ink / Ice Ink** (`ink`, `ink-dark`): primary text and the illustrative Terminate Session decision.
- **Slate Text / Mist Text** (`muted`, `muted-dark`): supporting prose, context and labels, not disabled text.
- **Cool Rule / Navy Rule** (`rule`, `rule-dark`): quiet dividers and container boundaries. Native select boundaries use muted text color for greater definition.
- **Blue Wash / Deep Blue Wash** (`soft`, `soft-dark`): research invitation, source panels and selected result-table cells, not the lifecycle field. Source aliases `plate` and `blue` resolve to soft and accent; they are not extra colors.

### Named Rules
**The Paired Roles Rule.** Switch the whole semantic palette together; preserve hierarchy and foreground/background pairing in both themes.

**The Readable State Rule.** Use explicit text and native or ARIA state alongside color; keep normal body-text pairings at least 4.5:1 in both themes.

## Typography

**Display Font:** Figtree Variable, with sans-serif fallback.
**Body Font:** Figtree Variable, with sans-serif fallback.
**Label/Mono Font:** JetBrains Mono Variable, with monospace fallback, for code and numeric data.

**Character:** A single variable grotesk connects the large, closely tracked identity with calm sentence-case reading. Both font families are self-hosted through the shared layout. The hierarchy is observed, not an imposed modular ratio.

Shared and reading styles use root-relative font sizes. Parenthetical pixel type sizes below are reference values at a (16px) browser default, not fixed reader sizing; spacing, borders and most breakpoints retain their existing units. Connect's profile channels stack at (37.5em), equivalent to (600px) at the reference default, so the layout also responds to larger browser font preferences.

### Hierarchy
- **Display** (`display`): home identity; the frontmatter's fluid clamp applies across desktop and phone, without fixed compact or narrow size overrides.
- **Hero thesis** (local `hero-thesis` role): the adjacent home statement uses `clamp(1.875rem, 3vw, 2.5rem)`, (weight 500), (1.14) leading and (-0.035em) tracking across desktop and phone. This local Figtree role does not change the shared headline roles.
- **Reading display** (`display-reading`): research case opening. Story has a related local opening with `clamp(2.75rem, 5.7vw, 4.5rem)`, (weight 580), (1.06) leading and (-0.04em) tracking.
- **Headline** (`headline`): shared section baseline. Story narrows the range to (30–40px, 1.16); case section headings use (28–38px, weight 550, 1.14). These adaptations do not change the font roles.
- **Title** (`title`): shared subsection baseline. Open product-index titles use (23px, 1.25), then (21px) at compact widths and (24px) on narrow screens.
- **Body** (`body`): shared base. Story prose uses (16px, 1.85); the case uses `body-reading`, reducing to (16px) at its smallest breakpoint. The unchanged long home introduction now occupies the Delivery intro slot at (1.0625rem, 1.8), including on phones. Home selected-work contribution copy stays at least (1rem), including on phones.
- **Label / secondary label** (`label`, `label-secondary`): navigation, actions, source notes and context in normal case. Local control weights rise to (500–600); this is not an uppercase eyebrow style.
- **Data** (`data`): case-table numerals; tabular figures align comparisons. The explorer history value uses (14px) monospace. General metadata remains Figtree.

**The One Reading Voice Rule.** Keep Figtree across headings, prose and interface; reserve JetBrains Mono for code and data rather than decorative technical labeling.

**The Relative Type Rule.** Use rem for authored font sizes and fluid clamp endpoints; preserve viewport terms, weights, unitless leading and tracking. Leave the root font size to the browser so reader preferences are not replaced with a fixed base.

## Layout

The shared centered container has an outer maximum width of (1296px), border-box sizing and `content-gutter` side padding; at (600px) and below the side padding is (24px). Rules and section headings share the same alignment. Spacing tokens describe repeated dimensions, not a requirement to round every local value onto a new scale.

Open product indexes use three equal columns, then stack at (600px). Story rows pair a narrow heading/context column with broader prose (`0.8fr / 1.55fr`, column gap `reading-column`); they stack at (760px). Research case rows use `0.8fr / 1.8fr` and the same column gap, stacking at (850px). Most reading is constrained to (66–72ch), with shorter leads and explanatory notes handled locally. Keep context before its body when stacking.

The solid full-width masthead stays sticky. Its inner container uses (76px) desktop minimum height and tightens spacing at (1100px). Navigation wraps below the identity at (900px), then becomes an explicit Menu disclosure at (760px) with a (64px) identity row. The same six links keep their order and destinations. Search and appearance are separate utilities inside the phone disclosure. Without JavaScript the phone index is expanded and nonsticky. A classic head bootstrap reserves the collapsed enhanced shell while modules initialize, preventing the expanded index from shifting the reading content. The pending state is released on window load, so a failed module exposes the native index rather than hiding navigation permanently. Scroll padding uses the (77px), (125px) or (65px) header allowance plus (16px).

Native product dialogs take Escape priority over a still-expanded background menu. The first Escape dismisses the modal and returns to its product trigger; a later Escape can close the menu. The homepage's existing closing invitation and Connect introduction explicitly support role conversations without claiming availability. Math styling belongs to the math-rendering component and loads only on pages that use it; visual tokens and typography are unchanged.

Long unbroken text inherits emergency wrapping (`overflow-wrap: anywhere`) from the body. The identity permits normal wrapping; in the phone masthead it takes available space (`flex: 1; min-width: 0`) so enlarged text can wrap beside Menu without changing the existing column ratios. The badge does not shrink or split its initials. Utilities and the compact appearance switch wrap as a group without hiding primary navigation.

The lifecycle is seven columns, four at (850px), then two at (600px) with the final step spanning both; its panel stacks at (600px). The explorer has control/result tracks (`1fr / 1.35fr`), stacking at (700px) with controls above results. Its internal padding reduces from (28–36px) to (24px 20px). Case facts and compact table layout adapt at (480px). These are component-specific max-width breakpoints, not a single universal device scale.

## Elevation & Depth

Editorial surfaces remain flat: ground, surface, soft tones and quiet rules organize reading, while saturated feature ground anchors the lifecycle. The explicitly requested Material-inspired product dialog is the exception: a scrim and two soft offset shadows separate it from inert background content. Primary actions do not lift. Lifecycle changes remain immediate; explorer feedback uses (150ms ease-out).

Native cross-document incoming snapshots fade 0→1 and rise (8px→0) after a (40ms) CSS delay over (260ms, cubic-bezier(0.16, 1, 0.3, 1)); the outgoing root fades over (220ms). This restrained full-page adaptation draws on the measured reference's (50ms) card delay and (20px) rise over (600ms), without copying its component-level movement into the document. The masthead and navigation hit areas stay steady. Only the small current-section rule travels between navigation labels over (220ms); never morph long-document geometry. The first eligible Home visit in a session uses a finite (720ms) fade with at most (8px) rise, not a blocking preloader; repeat visits, fragment entries and history restores bypass it. Selected initially below-viewport Home/Work evidence groups use once-only (380ms) opacity arrivals, without movement or replay on reentry. Base content is visible; unsupported or failed enhancement retains readable content, and focus, fragments, history restoration, print and reduced motion settle or bypass the relevant entrance. Reduced motion also disables native page transitions and returns smooth anchor scrolling to auto.

The guarded Lenis trial interpolates eligible vertical wheel input over (1s), only on visible screen documents at (761px) and wider with fine-pointer hover and no reduced-motion preference. Touch, ineligible input, known nested reading/control regions and unsupported or failed enhancement retain native scrolling. Eligibility changes and page lifecycle suspend the instance; modal holds suspend it before body locking and resume only after restoration. Pointer, keyboard, focus, link, hash/history and externally diverged scroll input cancel stale inertia without replacing native defaults. There are no content wrappers or route/anchor interception.

**The Rule and Tone Rule.** Separate and group with semantic tones, quiet borders and whitespace rather than lifting editorial content into floating cards.

## Shapes

Use `control` corners for primary actions, native selects and bounded explanatory surfaces; nested lifecycle buttons use `nested-control` corners. Open records stay unboxed. Native range geometry and native disclosure markers remain native, not replacements drawn to imitate them. Arrows, search, Menu and close use inline SVG; the outlined lowercase initials are an identity mark, not a glyph-icon system. Product dialogs and their footer action use the distinct `dialog` corner; the icon close control uses the circular corner. This is a user-requested modal exception, not a new global card shape.

## Components

### Actions

Primary links use accent fill/inverse text, an accent border, `button-primary` padding, a (48px) minimum height, (14px, weight 550) type and inline SVG arrows. Hover uses `brightness(0.91)` without movement. Text actions are open inline links with a (44px) minimum height, (14px, weight 500) type and underline on hover. The explorer reset is a transparent, rule-bordered (44px) control; hover changes its border to accent and ground to soft over the local transition.

Shared keyboard focus is an accent (2px) outline with (5px) offset; explorer controls use (4px) offset. Lifecycle controls override this with a white feature-ink (2px) outline and (3px) offset. Shared disabled buttons/inputs/selects use a not-allowed cursor and (0.65) opacity. No bespoke pressed-animation or field-error system is established.

### Native Fields and Appearance

Appearance is a native sun/moon checkbox with switch semantics and a (56×44px) hit area. Checked means dark, unchecked means light; the initial unstored preference follows the OS. JavaScript applies the theme before paint, stores explicit light/dark overrides when storage is available, and preserves a live choice when storage throws; CSS still follows system appearance without JavaScript. Focus, forced colors and reduced motion retain native accessibility.

Explorer selects use `select-policy` padding, muted borders, ground fill, (46px) minimum height and (15px) type; hover changes the border to accent. The native range has (44px) minimum height and accent-color, with its label, visible value and explanatory note kept together. Do not invent a free-text prompt field for this interface.

### Navigation

The text-led sticky masthead uses normal-case Figtree, six ordered familiar page labels and (44px) minimum-height links. The current page or ancestor is accent-colored through `aria-current="page"` or `location`, with a (2px) rule bounded to its label; hover changes text to accent. The decorative rule is hidden from the accessibility tree and is the only shared navigation element allowed to travel between positions. Selected same-site header/footer links opt into Astro hover/focus prefetch with its data-saver/slow-network handling; there is no client router, automatic archive crawl or prerender. Phone Menu is a native button with explicit expanded/controlled state, Escape dismissal and resize recovery. Breadcrumbs use an ordered list of ancestors and an unlinked current item. Scoped Work/About navigation stays within its section; local indexes identify in-page anchors. Search is a separate accessibly named SVG utility. The skip link remains above the sticky header on screen and is hidden only for print (`display: none` in the print media query). Footer primary links mirror the main order.

### Open Records and Tonal Panels

Product entries and story chapters are open records separated by quiet rules, with context in muted text and real contribution/source links. Do not inherit the unused first-draft feature-card or journey-control patterns still present in base CSS. Research and source panels share soft fill, a full rule border and functional corners. The lifecycle instead uses saturated feature ground, white primary text and a matching ground border, with a feature-rule separator below the controls. Padding adapts to content and viewport, rather than one card template governing every section.

### Lifecycle Selection

Seven native buttons form a labeled group, not ARIA tabs, within the section-sized cobalt field. Unselected buttons are transparent with feature-muted text; hover gives a feature-ink border and text. The selected button uses feature-ink white fill, feature-ground cobalt text and `aria-pressed="true"`. The more-specific selected rule retains cobalt text on hover. Focus uses the local white outline described above. Output copy uses feature-muted, with its strong label in feature-ink; text selection is feature-ground on feature-ink. Selection updates the heading, description and output in a polite atomic live region; there is no animated panel slide. Controls appear only after initialization. Without JavaScript, the first account plus the remaining static accounts remain readable.

### Policy Exploration

The explorer is surface-filled, rule-bordered and split into labeled controls and a decision/reason region. Native select/range input changes immediately update the signal and explicit action; Allow and Safety Escalation share accent, Block uses alert, and Terminate Session uses ink. The action is a polite atomic status associated with its reason. Reset restores the authored defaults. Controls stay hidden until initialized; without JavaScript the default example, explanation and source links remain. Synthetic-model labeling is product disclosure, not a decorative component title pattern.

### Product quick views

Explore enhances a real product-page link into a native modal dialog only for an unmodified primary click. Titles are plain headings, never arrows into the story. The dialog uses surface/ink roles, a full rule border, a (760px) maximum width, (24px) corners and `0 20px 64px rgb(5 15 31 / 28%), 0 6px 20px rgb(5 15 31 / 12%)` elevation; its scrim is `rgb(5 15 31 / 58%)`. A fixed header and footer frame the scrollable body. At (600px) and below it leaves (8px) viewport margins. Native modality plus edge focus handling contain keyboard focus; Escape, Close or an intentional backdrop click dismiss, restore focus and preserve the original scroll position. Open full page and no-JavaScript links retain ordinary navigation. The sidecar shows a static surface sample, not the application script.

### Native Disclosures

Case abstracts and explorer notes use semantic `details` / `summary`, retaining the native marker and keyboard toggle. The case variant has top/bottom rules, `native-disclosure` padding, (16px, weight 600) accent text and underline on hover. Explorer and archive variants use smaller local type/padding. Experience role details progressively interpolate intrinsic content size over (220ms, cubic-bezier(0.2, 0, 0.2, 1)) where supported, while native open state updates immediately; focused content, reduced motion and print settle without this interpolation. There is no capped height, delayed semantic state or scripted exclusive accordion. Content remains in the document. The sidecar previews demonstrate real native controls and static selected/unselected samples, not a reimplementation of application scripts.

## Do's and Don'ts

### Do:
- **Do** switch paired semantic roles together and keep an OS-following default until an explicit light/dark switch choice.
- **Do** keep Figtree as the reading/interface voice and monospace for code or data.
- **Do** align open records, quiet rules and bounded explanatory panels to the shared container.
- **Do** preserve native controls, explicit state text, visible focus and reduced-motion behavior.
- **Do** retain static reading and explanations when interactive enhancements are unavailable.
- **Do** allow long text to wrap and let the phone identity shrink beside Menu when readers enlarge text.
- **Do** keep the skip link available for screen keyboard navigation and hide it only in print.

### Don't:
- **Don't** blend superseded warm monograph or field-guide styling into this cool research-letter system.
- **Don't** turn every record into a floating card or add shadow-lift motion to the flat material.
- **Don't** communicate a decision or current selection by color alone.
- **Don't** treat an unused selector or one-off editorial composition as a reusable system component.