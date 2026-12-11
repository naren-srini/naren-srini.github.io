# Security maintenance

This portfolio is a static website. Security maintenance covers the current source, browser code, dependency lockfile and build/deployment configuration. Historical files under `archive/` are not intended to be deployed.

## Reporting a concern

If private vulnerability reporting is enabled for this repository, prefer that channel. Otherwise, use the contact channel on [the portfolio's Connect page](https://naren-srini.github.io/connect/) for an initial, non-sensitive message. Do not post credentials, private employer material or exploit details in a public issue. No response-time commitment is implied by this policy.

## Dependency and release controls

- Keep the declared pnpm version and generated lockfile synchronized. CI must continue using frozen installation and SHA-pinned actions.
- Review dependency-update pull requests before merging; the weekly Dependabot configuration does not enable automatic merging.
- Keep security overrides narrow. The KaTeX overrides are an explicit exception to two parents' declared `^0.16.0` ranges, not a SemVer-compatible patch. Math rendering, error behavior, accessibility and CSS/font compatibility must be checked before release.
- The release-approved `css-what@7.0.0` → `8.1.0` override addresses GHSA-4x64-245j-54h4, GHSA-2xp8-p559-r942 and GHSA-9j36-46c5-8qff. This is an explicit exception to SVGO and css-select's declared `^7` range. Verify escaped selector round-trips, deeply nested parsing/serialization, real SVGO optimization, frozen installation and full build/browser gates before release.
- Do not weaken escaping, math trust settings, workflow permissions or browser policy to make an update pass.
- Before publishing, run the relevant dependency, build, type, link and regression checks through an authorized execution path. A source review or a clean advisory lookup is not runtime verification.

## Local development and containers

- Compose publishes development port 4321 to host loopback only. Its container listener remains on `0.0.0.0` so forwarding works. This is not authentication or isolation from another container on the same network; do not use the development service as a production server.
- Keep environment files, private keys, Git metadata and local review/agent artifacts out of Docker build contexts. Keep required Astro source and pre-install workspace configuration available.
- Ignore rules do not remove already-tracked secrets or clean Git history. Revoke and investigate any actual credential exposure separately.
- Optional Docker images remain mutable tags; deployed digests, effective runtime configuration and the Compose image/toolchain mismatch require separate verification before container use.

## Hosting boundaries

The response-header block in `netlify.toml` applies only when Netlify serves the artifact. It does not configure GitHub Pages or nginx. The shared HTML declares a no-referrer policy, but that is not proof of effective deployed HTTP headers, HTTPS enforcement, HSTS, CSP or framing protection.

Account owners must separately verify publishing source/artifact provenance, branch and environment protections, preview access and secret policy, HTTPS and effective response headers. Changes to live provider settings and publication require explicit approval.
