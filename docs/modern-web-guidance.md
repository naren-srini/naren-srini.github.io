# Modern Web Guidance — local setup

Google's Modern Web Guidance is installed as the exact development dependency `modern-web-guidance@1.0.3`. This is development tooling only; it is not imported by the public website.

## Use

Run from this repository:

```sh
pnpm mwg --version
pnpm mwg search "responsive navigation menu"
pnpm mwg retrieve "navbar"
pnpm mwg search "readable responsive typography"
pnpm mwg retrieve "typography"
```

`pnpm mwg` sets `DISABLE_TELEMETRY=1` and `ENABLE_FILE_LOGGING=false` before starting the CLI. Calling the raw upstream binary or an unpinned package runner does not automatically inherit those protections. No automatic updates or upstream installer hooks were enabled. The global/corporate registry configuration was not changed; installation used a command-scoped public registry for the reviewed public package.

## Hermes integration

The project-owned adapter is `.hermes/skills/modern-web-guidance/SKILL.md`, with provenance in its `references/provenance.md`. The project was explicitly trusted through `hermes skills trust`; the exact trust entry was read back. Hermes loads the adapter for sessions whose workspace is this repository. It does not become a global skill for unrelated workspaces or change this chat's workspace.

The original package-supplied skill remains pending in pnpm's agent-skill approval system. Do not blanket-approve package skills: the reviewed Hermes adapter provides the intended workflow without activating upstream host-specific instructions. This is a local integration, not an official Google-maintained Hermes plugin.

## Verified installation

- npm archive SHA-512 matched the registry's published integrity.
- All **285 files** in the installed package matched the reviewed archive byte-for-byte.
- Installed npm version: **1.0.3**; local catalog: **213 guides**.
- Original upstream skill scan: **CAUTION**, 40 findings, explicitly approved by the user after disclosure. This was not called a clean scan.
- Final assembled Hermes adapter scan: **SAFE**, no findings.
- Native project-skill discovery, main guide loading and provenance loading succeeded in a project-scoped Hermes process.
- Real CLI search and retrieval succeeded. Both also succeeded with a smoke-test guard blocking network calls and child-process launches; a negative control rejected a raw invocation lacking the privacy opt-outs.
- `pnpm lint`, `pnpm build`, `git diff --check` and **24 Node tests** passed after installation. The build generated 19 pages; Astro checked 82 files with zero errors, warnings or hints. The two existing empty content-collection notices remain intentional.

This setup verification is not a new whole-site visual review, accessibility certification or field Core Web Vitals measurement. No portfolio design/copy changes or public deployment were performed for this installation.

## Update policy

Keep updates manual. Review the new exact package, its integrity, licenses, instruction changes and telemetry behavior; preserve existing customizations; rescan the adapter and repeat native-load/search/retrieval tests before changing the pin. Do not use the CLI's installer/update flow or enable experimental API opt-ins as an incidental research step.

## References

- https://developer.chrome.com/docs/modern-web-guidance/get-started
- https://github.com/GoogleChrome/modern-web-guidance
- https://hermes-agent.nousresearch.com/docs/user-guide/features/skills
