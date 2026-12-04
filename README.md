# PhysiForge — Physics 101 Laboratory

A physics calculator with a symbolic formula solver, 115 built-in formulas across ten categories, 36 constants and material properties, SI conversions, step-by-step solutions, scientific plots, and calculation history. Includes a redesigned cobalt/slate laboratory dashboard and a matching desktop palette.

## Attribution

Adapted from the original ThermoCalc source supplied with the PHY 101 project report, credited to Tanvir Hossin. The original Python solver, 33 original formula records, original unit conversions, original constants and tests are retained. Phase 1 adds 15 thermodynamics models, five new unit quantities and the Wien constant. This version changes the presentation, branding and packaging, and adds browser-only study tools. Confirm the original author's permission and your course's rules before publishing or submitting this adapted code. No license was supplied with the source; this package does not grant redistribution rights.

## New study tools (web)

- Thirteen guided textbook-style experiments spanning thermodynamics and five additional branches of physics. Load the inputs and press Solve to use the original calculation engine.
- Save built-in formulas for quick access; notes are stored separately for each formula (custom mode shares one notebook). Saved formulas and notes persist in the same browser/origin where local storage is available.
- Download the plotted graph as PNG; print or save the last displayed calculation and derivation as PDF using the browser print dialog. Print output excludes mutable input fields and the graph (download separately).
- Laboratory guide, history count, updated dark/light palettes and a responsive dashboard.

The desktop version has matching branding and a new palette; the additional study tools are web-only.

## Run the web application (Windows / VS Code)

Open a terminal in this project folder. Python 3.10+ is recommended. Install dependencies in a virtual environment (preferably outside this folder if you will publish the project):

```powershell
python -m venv ..\physics101-venv
..\physics101-venv\Scripts\python.exe -m pip install -r requirements.txt
..\physics101-venv\Scripts\python.exe serve.py
```

Open http://localhost:8000 in a browser. The HTML must be served via the Python server, not opened as a local file. An internet connection is needed for the existing CDN-hosted KaTeX, Chart.js and Google Fonts assets. Use Ctrl+C to stop the server.

Alternatively, with dependencies installed globally, run `python serve.py`.

## Desktop application and tests

```powershell
..\physics101-venv\Scripts\python.exe -m pip install -r requirements-desktop.txt
..\physics101-venv\Scripts\python.exe desktop.py
..\physics101-venv\Scripts\python.exe -m pytest -p no:cacheprovider
```

The desktop GUI requires Tkinter (normally included with the standard Windows Python installer). The original suite contained 121 tests before catalogue expansion; the expanded suite includes textbook benchmarks and round-trip checks. The web application and desktop GUI use the same calculation engine.

## Example

Select Ideal gas law, leave P blank, enter V = 10 L, n = 1 mol, T = 300 K, and retain the default R. Solve for P. The expected result is approximately 249.434 kPa. The working and pressure–volume plot should appear.

## File guide

| File | Responsibility |
| --- | --- |
| public/index.html | Rebranded web interface, original browser calculations |
| public/studio.css | New responsive dashboard design and print styling |
| public/studio.js | Guided experiments, bookmarks, notebook, chart download and printing |
| thermocalc/solver.py | Symbolic/numeric equation parsing, solution, steps, graph data |
| thermocalc/formulas.py | Built-in physics equations and variable metadata |
| thermocalc/units.py | Physical quantity and SI conversion tables |
| thermocalc/constants.py | Physical constants and material properties |
| thermocalc/__init__.py | Package exports |
| api/calc.py | Shared HTTP JSON API |
| serve.py | Local web server |
| desktop.py | Desktop interface (matching palette) |
| tests/test_thermocalc.py | Original physics and API test suite |
| requirements.txt | Web dependencies |
| requirements-desktop.txt | Desktop and test dependencies |

## Publishing

The folder contains no pre-existing repository history, remote configuration, hosting configuration, credentials, or generated caches. You may initialize a new repository after confirming permission to redistribute. Do not add a virtual environment or generated caches. Hosting the website later requires a Python-capable deployment; a static HTML-only host cannot execute the calculation API.

## Phase 1: expanded thermodynamics

The 15 new formulas are Boyle, Charles, Gay-Lussac, Avogadro, Dalton (three gases), mean translational kinetic energy, monatomic internal energy, area and volume expansion, Boltzmann entropy, ideal Otto and Diesel cycle efficiencies, Wien displacement, plane-wall thermal resistance and thermal diffusivity. The original solver is unchanged. Formula notes explain assumptions; the generic solver does not enforce all model-specific inequalities or integer counts. Multiple mathematical roots may need physical interpretation. The delta-marked area/volume units represent signed changes. Inverse equations may fail or have nonunique solutions.

Validation: 160 tests passed, including the original 121, 15 additional catalogue round trips, 15 textbook benchmarks, two signed expansion checks, six conversion checks and one catalogue integrity check. Browser-level rendering has not been independently verified.

## Phase 2: introductory physics expansion

Adds 67 equations: 20 mechanics, 15 electricity and magnetism, 12 waves and oscillations, 10 optics, and 10 modern physics. All 48 prior equation records and original solver logic are retained. Signed kinematics, signed optical distances, angle conversion to radians, electrical units and quantum constants are included. Five new guided examples are available in the browser. The new catalogue is automatically available in the desktop app.

The solver is a generic scalar engine: formula notes state assumptions, sign conventions, integer restrictions, angle ranges and positivity requirements that are not all enforced. Inverse solutions may be nonunique, may select a nonphysical branch, or may fail numerically. For photoelectric emission a negative kinetic-energy result means no emission. Some prior positive-only units disallow zero; signed units allow zero or negative values where appropriate. Decibels are treated as a separate logarithmic level, not a unit conversion to intensity. Existing custom-equation unit guesses are unchanged, so choose correct units manually. Not a replacement for experimental validation. The original 48 round trips remain covered; new models use physically selected benchmark cases and representative inverse tests rather than synthetic round trips of every variable.

Phase 2 validation: 252 tests passed (160 retained regression cases, 67 new numerical benchmarks, 14 new conversions, 10 selected inverse tests and one full catalogue integrity test). All 13 guided examples also produced valid API responses. Browser-level rendering remains unverified.

## Phase 3: integrated Physics workspace

PhysiForge groups the unchanged 115 equations into six subjects, preserving all ten original formula categories. The browser subject cards and selector filter the library (without changing the currently loaded equation); multi-term search matches names, equations, notes, variable labels and units within that scope. Reset clears search and scope. The metrics derive from the loaded API catalogue. The desktop has a subject selector and expanded search. Existing browser storage keys are retained so notes, bookmarks, theme and history persist on the same origin. The thirteen experiments, graph export, printing and unit converter are retained. The original engine, API and Python tests are byte-identical to Phase 2. The new subject navigation has independent JavaScript tests.

Phase 3 checks: 252 Python tests passed, 3 Node.js catalogue-navigation tests passed, original API and engine files verified byte-identical, and JavaScript syntax and CSS parsing checked. To rerun navigation tests (optional Node.js 18+): `node --test tests/test_subjects.cjs`. Browser navigation was blocked in the verification environment, so responsive appearance, chart rendering and click-through interactions require local testing. Desktop GUI rendering was not tested. No deployment or Git metadata is included.

## Phase 4: Learning Studio

Open the Learning Studio cards from the web dashboard. The existing calculation engine and all 115 catalogue records are unchanged.

- **Theory & derivation:** reference for all 115 catalogue formulas, with variables, units and the original assumptions/notes. Eighteen selected introductory formulas (three per subject) have additional conceptual explanations and three-step derivations or motivations; this is not a complete derivation textbook. The calculator still supplies algebraic rearrangement and substitution for its supported solutions.
- **Practice:** eighteen fixed problems with independently specified numerical benchmarks cross-checked against the existing API. Enter a number in the requested unit. Grading uses 1% relative tolerance (absolute 1e-12 only for a zero expected answer). Show worked solution invokes the existing API and does not count as a correct attempt.
- **Virtual experiments:** six simplified, slider-driven instructional models (ideal gas, constant acceleration, resistor, traveling wave, refraction, radioactive decay). Diagrams and mathematical plots update immediately. These are idealized deterministic models rather than physical experiments or numerical time-stepping simulations.
- **Compare:** nine curated formula pairs, including their catalogue variables and conditions.
- **Scientific calculator:** evaluates numerical expressions via the original API; radians for trigonometric inputs. No JavaScript eval.
- **Dictionary:** 36 searchable introductory definitions.
- **Explore plot samples:** after a successful solve with plot data, use a slider to inspect the exact discrete (x, y) points returned by the existing solver. The other variables were held fixed during plotting; moving the slider does not trigger a new solve or alter the workspace. Gaps between valid points may conceal invalid model regions.
- **Learning progress:** attempts, correct attempts, accuracy and problems answered correctly at least once, stored locally with key `pf-practice-v1`. It is not an authenticated account or a measure of comprehensive physics mastery. The reset button clears this local practice record only.

Phase 4 adds `public/learning.css`, `learning-data.js`, `learning-models.js`, `learning.js` and `tests/test_learning.cjs`. All other existing features and desktop branding remain. The learning studio is web-only. Run `python serve.py` as above. For optional JS tests run `node --test tests/test_subjects.cjs tests/test_learning.cjs` from the project root with Python available in PATH.

Validation: 252 Python regression tests and 13 Node tests passed; the latter include 10 new test cases, all 18 practice answers checked against the API, and six simulation benchmarks. As with Phase 3, browser-level visual rendering and full click-through interactions require local verification if the test environment blocks navigation. No Git or deployment metadata is included.

## Final audit release (1.0.1)

Read `AUDIT_REPORT.md` for the confirmed fixes, measurements, validation and remaining limitations. All 115 formula records, 36 constants, 178 units and learning content remain byte-identical to Phase 4. Solver changes are limited to finite-range validation and filtering non-finite plot coordinates. The API now caches compact catalogue JSON, checks malformed/oversized HTTP requests and returns strict finite JSON. The browser ignores stale responses, clears outdated results, coalesces duplicate descriptions, and optimizes search and simulation rendering. The desktop clears outdated working/plots and uses the PhysiForge branding consistently.

Run the complete automated test suites from the project folder:

```powershell
python -m pytest -p no:cacheprovider
node --test tests/test_subjects.cjs tests/test_learning.cjs tests/test_ui_audit.cjs
python tests/smoke_desktop.py
```

Node.js is optional and only needed for JavaScript tests. The desktop smoke test requires a graphical display and desktop dependencies. Results: 272 Python tests, 19 Node tests, and one real Tk GUI smoke scenario passed. Browser navigation was denied by the verification environment; browser visual and end-to-end tests remain outstanding. The browser request timeout does not terminate running SymPy computations on the server. Run locally or behind suitable worker resource limits; do not expose the development server directly to the public internet.

## Version 1.1 — Observatory learning release

Use this version in preference to the Phase 4/V1.0.1 archive. The historical notes above describe those earlier releases, not the current content counts.

- **Theory:** all 115 catalogue formulas now have individual concept explanations, a derivation or physical motivation (including empirical laws and definitions), variables/units, applications, assumptions and common mistakes, and a numerical practice link. The original 18 curated derivations are retained; 97 additional concise explanations were written for the catalogue. These are introductory notes, not full textbook proofs.
- **Practice:** 115 checked numerical questions, one per formula. Original 18 questions and local progress IDs retained. Added 97 examples from existing independent numerical benchmarks plus 13 extra original-catalogue examples (some overlap with retained practice items). Filter by topic and reveal the API-generated steps. Progress is local only.
- **Virtual laboratory:** 12 parametric models, each with 2–4 controls, chosen sweep axis, animated parameter sweeps, reset, numerical readout, live schematic/plot and CSV export with fixed-parameter metadata. Refraction handles total internal reflection without plotting a false real ray; photoelectric threshold reports no emission. The models are independent educational approximations, not a replacement for the original equation solver. Wave and projectile animations represent selected time or flight fraction; other sweeps may not represent physical time. Schematic dimensions are illustrative.
- **Other tools:** all prior formula comparisons, dictionary terms, graph explorer, scientific calculator, notebook, bookmarks and history retained. Learning Studio cards now describe each tool. New graphite/copper/cyan theme for both web modes and matching desktop dark palette. Explicit theme tokens for text, inputs, dialog and plot labels. Desktop learning studio remains unavailable.
- **Run:** `python serve.py` from this folder. Python dependencies unchanged. For tests: `python -m pytest` and `node --test tests/*.cjs` (Node.js and Python on PATH). See `RELEASE_NOTES.md` for current validation and limitations.
