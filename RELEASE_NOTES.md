# PhysiForge 1.1 — Observatory Learning Edition

## Current release

115 formulas and 6 subjects; 36 constants, 178 units; 13 guided experiments; 115 theory references with derivation or motivation; 115 practice questions; 12 parameterized virtual experiments; 9 comparisons; 36 dictionary terms. Existing notebook, bookmarks, graph explorer, export, history, converter and desktop features retained. No Git or Vercel configuration included.

## Verification

- 272 Python regression tests passed (9.38 s).
- 42 Node.js tests passed (3.95 s), including 23 new tests: 115-lesson coverage, 12 simulation numerical benchmarks/sweep tests, edge cases, both palettes' base-surface text contrast, practice data validation and four DOM-double integration tests.
- All 115 practice answers independently expected and verified against the existing physics API (existing benchmarks reused, thirteen original-catalogue examples added where needed).
- All 115 lesson screens and 12 experiment screens rendered using a minimal DOM double; controls, reset, axis switching and practice feedback checked. This is not a browser rendering test.
- Actual Linux Tk desktop smoke test passed.
- CSS parsing and unique static IDs verified. Core solver, formula catalogue, constants, units, API and server byte-for-byte identical to V1.0.1.
- Both palettes meet 4.5:1 for tested core text tokens on four base surfaces; this is not a complete WCAG audit.
- Local HTTP static asset response confirmed. Chromium localhost navigation blocked by environment (`ERR_BLOCKED_BY_ADMINISTRATOR`); browser rendering, responsive layout, animation smoothness, download click behavior and Windows GUI appearance still need local manual verification.

## Scope and limitations

97 new concise concept/motivation explanations supplement 18 original multi-step curated derivations. Empirical laws and definitions are motivated rather than falsely presented as mathematical proofs. All models are idealized; schematic drawings are illustrative, not to scale. Parameter sweeps are not always time animations. Learning tools are web-only. Existing scientific constraints and single-equation solving limitations from V1.0.1 remain; general dimensional analysis and multi-equation solving have not been implemented. KaTeX and Chart.js still load externally; the virtual lab itself uses native SVG and JavaScript. Progress is stored locally, not synchronized. Original attribution retained in README.

Run `python serve.py` from the extracted `physiforge` folder. To test: `python -m pytest` and `node --test tests/*.cjs` with Node.js installed.
