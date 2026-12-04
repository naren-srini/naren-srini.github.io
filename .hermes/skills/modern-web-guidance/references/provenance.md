# Installation provenance

- Upstream: https://github.com/GoogleChrome/modern-web-guidance
- Source repository: https://github.com/GoogleChrome/modern-web-guidance-src
- Documentation: https://developer.chrome.com/docs/modern-web-guidance/get-started
- Package: `modern-web-guidance@1.0.3`, exact development dependency in this project; `pnpm-lock.yaml` records integrity.
- Reviewed archive: `https://registry.npmjs.org/modern-web-guidance/-/modern-web-guidance-1.0.3.tgz`
- Archive integrity: `sha512-X9X/4ML15R05w8kYqc29x8h2ctlKqczLQOeTULnPIM5gTpvuYi0shE4jq1NAsMgJmQaZNX/2HAgXpjcjafIOrg==`
- Upstream skill revision: `2026_11_26-0b45137d` (separate from npm version).
- License: Apache-2.0. The installed package retains `LICENSE` and `THIRD_PARTY_NOTICES`.

## Review and adaptation

The unmodified upstream skill was scanned with Hermes' community-source scanner. Its CAUTION verdict contained structural size/executable-bit notices, documentation-code examples, and a vocabulary-array pattern match. It was not represented as a clean scan. The user explicitly approved proceeding with a reviewed, pinned project-local installation despite that verdict.

The runtime CLI and search implementation were inspected before execution. Search and retrieval use packaged local guides/vector data. The CLI's default usage telemetry can transmit search queries; the supported `DISABLE_TELEMETRY=1` opt-out is applied by the `pnpm mwg` script before every invocation. File logging is also disabled. No upstream installer, update flow, background update service, permission allowlist or agent hook is installed.

The adapter's SKILL.md was authored for Hermes. It replaces upstream unpinned package-runner and automatic host-specific guidance with this project's exact dependency and scope/privacy rules. The full guide corpus remains in the installed npm package, rather than duplicating executable bundles in the active skill directory. The package manager's pending approval for the original bundled agent skill is deliberately not activated; this reviewed adapter is used instead.

This is a local integration, not endorsement or an official Hermes distribution by Google. Installation verification is reported separately from website quality measurements. No deployment approval is implied.
