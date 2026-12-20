# REA observations on the live page

Chromium 156.0.8078.129, headless, CDP at `http://127.0.0.1:9222`, page `https://opentape-nekt0.vercel.app/`.

## What was observed

`list_browser_targets` returned one page target (`1CE4034315B762BA6C24E36BCDD3BE6B`) with the expected title and origin, and excluded one non-matching origin, one unsupported URL and four non-page targets.

`inspect_web_page` captured 660 DOM nodes. The chart is present as an inline `<svg>` with a gradient `<defs>`, a `<polygon>` area fill and a `<polyline>` path, plus five `svg` elements in the quote tiles. Three deferred script tags load `data.js`, `markets.js` and `app.js`. No storage keys were present, which matches the page's use of `localStorage` only for saved endpoints.

`analyze_web_bundle` parsed 2 of 2 scripts, 4,782 AST nodes, and found 2 chunks, 1 inference and 0 endpoint candidates. That is the useful negative: the base page is static and the lab is a lazy `import('./lab/ui.mjs')`, so no strategy code is reachable without exercising the route. The lab modules were read from the repository at the same commit instead.

## Evidence

- targets: `ev_c80eb7914b56436d8e8f243b26900253d999ff0da6211065f4daef8d7340c59c`
- page: `ev_511fbd174f16925f57d9a36f966cad27c912b0b384bafbcfa49e9c8abb494aa0`
- bundle summary: `ev_81e46bddcd0ce4ea654fdfed00d4f3239c72694735e7a2f5a7ca251f5e1c8c3c`
- bundle parent: `ev_72c600cb77a49a9575c07441ebc2ccc8f8afbe45ba7c923c2d1ab6bae10ef6a3`

## Limits

Static bundle findings are not runtime reachability, and the page inspection was policy-filtered for console text, JSON body shapes and script sources. Only the base route was live-inspected; the `#outlook` and `#bots` routes were not driven, because the modules were available at the commit and the browser run was there to confirm the deployed base page, not to re-derive the lab.
