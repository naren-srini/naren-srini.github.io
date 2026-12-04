# Portfolio favicon

The tab identity is the lowercase **ns** monogram in Figtree Variable at weight 650, on the portfolio's cobalt `#1757dc` field with white initials. Rounded-square artwork follows the masthead's typographic identity; it is not an avatar or portrait.

## Assets

- `public/favicon-ns.svg`: self-contained outlined vector; no font/network/runtime dependency.
- `public/favicon-ns-32.png`: 32px browser fallback.
- `public/favicon.ico`: 16/32/48/64px conventional browser fallback.
- `public/apple-touch-icon-ns.png`: opaque 180px touch icon.
- `public/mark.svg`: legacy URL updated to the same current artwork.

The shared layout uses the new favicon-ns paths so a browser does not need to reuse the old mark.svg cache entry. A tab still needs to load the updated HTML; this does not change a published site's cache before deployment.

## Provenance and regeneration

Original typographic artwork, outlined from the existing self-hosted Figtree package. No font software is embedded in the SVG. Generate with `python3 scripts/render_favicon.py` using the locally available FontTools/Pillow and the project's installed Sharp. These optional rendering utilities are not required to serve or test the committed assets.

The generator records source, dimensions, hashes and a labeled native-size light/dark asset sheet in `.impeccable/review/favicon/`. The sheet is an asset preview, not a screenshot of browser chrome.

## Verification

`node --test tests/favicon.test.mjs`: 3 tests pass after observed RED failures for the old reference/missing assets. Checks include 16px rasterization, no embedded text/image/script dependency, legacy-alias consistency and ICO/PNG dimensions.

All 19 development routes expose the updated icon links. Fresh parent verification also checked all 19 current local production routes: each references the new SVG, PNG and touch URLs. All five assets return HTTP 200 with correct image MIME types, byte-for-byte source equality and provenance-matching SHA-256 values; see `production-http-check.json`. The three favicon tests were rerun successfully.

The independent bounded favicon review (`deleg_d9e14832`) passed with no security concerns, logic errors or material fixes. It independently inspected SVG self-containment, decoded ICO frames, PNG dimensions, native-size legibility, cache-fresh head references and generator safety. Its scope is the favicon assets and implementation, not whole-site or deployed browser-chrome approval.

Generator reproducibility remains dependent on the local font/tool environment; provenance does not yet fingerprint tool versions, and regeneration overwrites outputs non-atomically. These are nonblocking maintenance limits for the inspected committed artwork, not runtime font dependencies. No publication or refresh of an already-open live-site tab is implied.
