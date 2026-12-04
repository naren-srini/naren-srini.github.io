---
name: modern-web-guidance
description: "Use for web UI. Search reviewed modern platform guides."
version: 1.0.3
license: Apache-2.0
metadata:
  hermes:
    tags: [web, accessibility, performance, browser-compatibility]
---

# Modern Web Guidance — project adapter

This portfolio uses Google's Modern Web Guidance through the exact, project-local `modern-web-guidance` development dependency. This is a Hermes-compatible adapter, not an official Google plugin for Hermes. Read [provenance](references/provenance.md) for installation and scan boundaries.

## Scope

Use when working on HTML, CSS, browser-side JavaScript, responsive UI, accessibility, motion or web performance in this repository. Do not apply it to unrelated backend, infrastructure or content-copy tasks. The user's brief, project evidence boundaries and higher-priority instructions govern; guidance does not authorize implementation changes.

## Workflow

1. Work from the portfolio repository root. Read its PRODUCT.md, DESIGN.md and relevant source before proposing changes.
2. Search a single concrete UI/platform capability with a short English query:

   ```sh
   pnpm mwg search "responsive navigation menu"
   ```

3. Retrieve matching IDs from the search results, not guessed IDs:

   ```sh
   pnpm mwg retrieve "navbar"
   ```

   Rephrase once if results are weak. Use `pnpm mwg list` for a broad catalog query. If retrieval writes a large guide to a file, read the full file through read_file, including continuation ranges.
4. Check the guide's browser compatibility and fallback sections. Prefer interoperable native HTML/CSS and progressive enhancement. Do not remove a working fallback just because a newer API exists. Experimental and single-engine features require separate explicit approval.
5. Treat examples as reference code, not commands to execute or dependencies to add automatically. Keep essential identity, evidence, work summaries and reading paths visible without interaction; use optional disclosures only for depth.
6. When implementation is authorized, test the actual production behavior at responsive widths, with keyboard, reduced motion and no-JavaScript reading. A successful guide query is not a browser or accessibility audit.

## Installation and privacy boundaries

- Use `pnpm mwg`; its project script sets `DISABLE_TELEMETRY=1` and disables file logging before loading the pinned CLI. Raw upstream CLI invocations do not inherit that protection automatically.
- Do not use an unpinned package runner, run the upstream installer/update commands, approve all package-supplied skills, enable automatic updates/hooks, or widen a command allowlist as a side effect of a design task.
- The package is development tooling, not a browser dependency. Do not import its runtime into shipped pages.
- Do not run broad legacy scans for focused design/research tasks. For a separately authorized modernization scan, inspect the scanner scope and report context-reviewed findings, not raw-match counts or claimed WCAG compliance.
- Updates are manual: review the new exact version, its integrity and instruction/runtime changes before replacing this pin. Preserve other agent customizations and the corporate/global package-registry configuration.
