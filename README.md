# Yashas K N — Engineering Field Notes
Personal portfolio featuring RepoLens (restricted research project) and OpsBlaze (public operational-intelligence research). Static output, no backend, no analytics, no external AI services.
## Build
Python 3.12+ and optional Node for syntax check:
```sh
python build.py
python tests/test_static.py
node --check dist/app.js
```
The output is `dist/`. Serve it under the GitHub Pages project path `/Portfolio/`:
```sh
mkdir -p .preview
ln -s ../dist .preview/Portfolio
python -m http.server 8000 --directory .preview
```
Open http://localhost:8000/Portfolio/. Windows users can instead copy the dist directory to a Portfolio directory under a new preview folder.
## Optional browser qualification
Install a compatible Playwright test runner and its browser distributions, then run `python tests/browser.py` after building. Set `BROWSERS=chromium` to narrow the scope; set `AXE_JS` to a local axe-core distribution and `SCREENSHOTS` to an output directory. Browser tests do not establish field performance or WCAG conformance.
## Content maintenance
Edit `build.py` for site content; `public/` for CSS, JS and original graphics. Update public evidence only after checking immutable sources. Do not copy private RepoLens source, private metrics, personal resumes or unverified credentials into the repository. Technical notes are unpublished, not peer-reviewed papers.
## Deployment
Project base path is /Portfolio/. A Pages deployment is not a release approval; qualify build, privacy, accessibility and responsive behavior first. GitHub Pages publishing source must be configured to Actions before manual deployment. Actual public deployment must be verified separately.
