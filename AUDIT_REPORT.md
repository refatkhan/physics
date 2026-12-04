# PhysiForge 1.0.1 — final audit

## Scope

Audited the actual Phase 4 archive. All 115 formula records, 36 constants, 178 units, learning content and six simulation models remain byte-for-byte identical. Original mathematical methods were retained; changes to the solver add finite numeric-range checks, plot-range safeguards and non-finite-coordinate filtering. No Git or deployment configuration included. Original attribution remains in README.

## Confirmed fixes

| Area | Issue | Change |
|---|---|---|
| Web calculation | A delayed result could appear under a different equation or after an edit/clear. | Revision-based invalidation; duplicate solve lock; stale result cannot unlock newer request. |
| Custom equations | Concurrent descriptions could race; invalid or empty expressions could leave old state. | Coalesce matching in-flight descriptions; invalidate on navigation/edit; require successful current description before solving. |
| Result state | Old working and plot remained after an unsuccessful solve or input edit. | Clear outdated output and plot; show error without previous derivation. |
| Unit converter | Older response could be labeled with newer unit selection. | Request sequencing and captured destination unit. |
| API | Malformed or negative Content-Length could fail or block; any API subpath returned catalogue. | Explicit endpoint and length validation, 400/404/413 responses, strict JSON, local socket read timeout. |
| Numeric range | 1e308 MPa to Pa, or x=1e308 J in eV, returned Infinity. | Reject non-finite input conversions or results; filter non-finite plot coordinates. |
| Browser storage | Corrupted history/theme/custom value could break or confuse startup. | Validate persisted shape and normalize theme. |
| CSV | Spreadsheet formula-like cells could be evaluated on opening. | Prefix risky cells in web and desktop CSV export. |
| Desktop | Old ThermoForge masthead and export filename; stale graph/working after clear or error; custom errors overwritten. | Consistent naming, clear output together, preserve custom error. |
| UI | Narrow toolbar and disabled-state issues. | Responsive CSS adjustments, disabled state feedback; visual verification outstanding. |

## Performance changes

- Cache serialized catalogue bytes once per process; use compact UTF-8 JSON.
- Reuse rendered library buttons rather than re-typesetting formulas on every filter.
- Cache normalized search text per catalogue object and debounce search input by 100 ms.
- Build reverse unit lookup once after catalogue load.
- Coalesce identical pending custom descriptions and reduce duplicate initialization rendering.
- Precompute simulation samples for the selected model; coalesce slider redraws per animation frame.
- Add a 20-second client request timeout (not server-side cancellation).

Measured on the audit environment, identical catalogue object: original JSON encoding 77,131 bytes; compact UTF-8 encoding 69,593 bytes (9.77% smaller, 7,538 bytes saved). Median of five runs of 500 in-process operations: original serialization approximately 357 microseconds per call; cached retrieval approximately 0.03 microseconds per call. This microbenchmark excludes network, startup, and rendering; it is not a claim about total application speed. Search/render changes were not timed in a real browser.

## Verification

- 272 Python tests passed (252 prior + 20 new; 9.36 seconds in final run), including real localhost HTTP catalogue, solve, conversion, malformed requests, and eight static assets; three overflow regressions.
- 19 Node.js tests passed (13 prior + 6 new, 2.76 seconds), including real workspace functions under a minimal DOM test double for stale solve, duplicate solve, custom description, stale working, corrupted history, and converter race. These are not full browser tests.
- Real Tkinter desktop GUI smoke scenario under Xvfb: startup, ideal gas 249.434 kPa, derivation, chart selection, clear, invalid input, history restore, invalid custom equation, 2+2=4, 100 °C -> 212 °F, subject search.
- JS syntax checked for all scripts; CSS top-level parsing succeeded; duplicate HTML IDs absent.
- Original formula, constant, unit and learning data files compared byte-for-byte with Phase 4.

## Remaining limitations / release checklist

- Chromium was launched, but navigation to localhost returned ERR_BLOCKED_BY_ADMINISTRATOR. Real browser rendering, mobile layout, chart export, printing, dialog interactions, and cross-browser behavior have not been verified end-to-end. Verify on your own Chrome/Edge before publishing.
- CDN-hosted KaTeX, Chart.js and font assets still require internet for full appearance; formulas have a text fallback and the graph shows a library-loading error when unavailable. The app is not fully offline.
- Existing scalar model limitations remain: no general dimensional-consistency checks for custom expressions, some physical constraints only documented, multiple roots may need interpretation, incomplete inverse coverage; the graph joins valid sample points and can conceal invalid regions. No physical formula assumptions were silently changed.
- The parser whitelist and HTTP validation are not a complete security audit or a sandbox; pathological symbolic expressions can consume resources. The browser timeout does not terminate the backend task. Public deployment should use isolated workers, CPU/memory/time limits, request throttling, and independent security review.
- New learning tools remain web-only; local storage is not a user account or cross-device sync. Detailed derivations cover 18 selected formulas.
- Desktop smoke ran on Linux/Xvfb rather than Windows; platform-specific appearance remains to be verified.
