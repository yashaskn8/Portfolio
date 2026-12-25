# Yashas K N — Computational Engineering Studio
Personal portfolio featuring RepoLens (restricted research project) and OpsBlaze (public operational-intelligence research). Static output, no backend, no analytics, no external AI services.
## Build
Python 3.12+ and optional Node for syntax check:
```sh
python build.py
python tests/test_static.py
node --check dist/app.js
node --check dist/repolens.js
node --check dist/opsblaze.js
```
The output is `dist/`. Serve it under the GitHub Pages project path `/Portfolio/`:
```sh
mkdir -p .preview
ln -s ../dist .preview/Portfolio
python -m http.server 8000 --directory .preview
```
Open http://localhost:8000/Portfolio/. Windows users can instead copy the dist directory to a Portfolio directory under a new preview folder.
## Reproduce website qualification
CI uses Python 3.12 and Node 24 with pinned Playwright and npm dependencies. From the portfolio root, install the QA tools (not website runtime dependencies):
```sh
python -m pip install -r qa/requirements.txt
python -m playwright install chromium firefox webkit
npm ci --prefix qa --ignore-scripts --no-fund --no-audit
python build.py
python tests/test_static.py
node --check dist/app.js
node --check dist/repolens.js
node --check dist/opsblaze.js
python scripts/check_asset_budget.py
```
Linux CI uses `python -m playwright install --with-deps chromium firefox webkit` to provide system libraries. Run the installed browser tests with axe enabled (POSIX shell):
```sh
AXE_JS="$PWD/qa/node_modules/axe-core/axe.min.js" python tests/browser.py
python tests/accessibility_modes.py
```
In Windows PowerShell, use `$env:AXE_JS = (Resolve-Path qa/node_modules/axe-core/axe.min.js).Path` before `python tests/browser.py`. These are the documented commands, not a claim of a fresh Windows run. Set `BROWSERS=chromium` to narrow browser coverage and `SCREENSHOTS` to save screenshots. The hosted workflow audits six routes with Lighthouse; browser checks include no-JS fallback, text spacing, CSS font-size enlargement, reduced motion and keyboard focus. They do not establish field performance, actual browser zoom, full WCAG conformance or project engine behavior.
## Offline public candidate arithmetic
Download the raw pinned [report](https://github.com/yashaskn8/OpsBlaze/blob/670e37c980a37fac04af9eb77176ce68884c6e55/docs/engineering/TITAN_OMEGA_IX_FRESH_EVALUATION_RESULTS.json) and [manifest](https://github.com/yashaskn8/OpsBlaze/blob/670e37c980a37fac04af9eb77176ce68884c6e55/docs/engineering/TITAN_OMEGA_IX_FRESH_EVALUATION_MANIFEST.json) as files, not HTML previews, then run:
```sh
python scripts/recount_published_ranks.py TITAN_OMEGA_IX_FRESH_EVALUATION_RESULTS.json TITAN_OMEGA_IX_FRESH_EVALUATION_MANIFEST.json
```
This checks byte identities, counts candidate ranks, reconciles declared partitions, reported extraction counts and candidate summary arithmetic. It neither executes either engine nor fetches the original dataset. Incumbent per-case ranks, independent holdout custody, completeness of the original dataset, autonomous incident detection and production results are not verified.
## Premium visual architecture
The homepage features original labeled conceptual artwork and a separate Engineering Atlas using native radio controls and SVG; the two case pages provide progressive teaching interactions. See [design decisions](docs/design/DESIGN.md), [tokens](docs/design/DESIGN_TOKENS.json), and [design-skill qualification](docs/design/DESIGN_SKILLS_QUALIFICATION.json). Route-specific local assets are enforced by the asset checker; enhanced routes are capped at 64 KiB eager uncompressed bytes and other routes retain 56 KiB. Responsive hero image selection is separately bounded to 48 KiB. Existing published benchmark evidence remains unchanged. The four Lighthouse release categories each require at least 99; individual lab runs are not field guarantees.
## Content maintenance
Edit `build.py` for site content; `public/` for CSS, JS and original graphics. Update public evidence only after checking immutable sources. Do not copy private RepoLens source, private metrics, personal resumes or unverified credentials into the repository. Technical notes are unpublished, not peer-reviewed papers.
## Deployment
Project base path is /Portfolio/. A Pages deployment is not a release approval; qualify build, privacy, accessibility and responsive behavior first. GitHub Pages publishing source must be configured to Actions before qualified deployment. The existing gated workflow runs on main pushes and supports manual dispatch. Actual public deployment must be verified separately.
