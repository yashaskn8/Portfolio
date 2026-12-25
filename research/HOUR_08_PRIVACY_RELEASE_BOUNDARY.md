# Hour 8 — Privacy and release artifact boundaries

Reviewed 25 December 2026 UTC. Primary sources; no hiring-outcome claim.

| Source | Observation and disposition |
|---|---|
| [GitHub Pages, data collection](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages) | Pages logs visitor IPs for security. Distinguish host data collection from the portfolio's local controls. Implemented disclosure. |
| [GitHub Pages custom workflows](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages) | Explicit Pages setup and qualifying deployment job. Existing manual workflow retained; deployment is not established by CI. |
| [MDN referrer policy](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/meta/name/referrer) | Explicit policy possible; deferred rather than imply existing disclosure defect. |
| [MIT MechE Communication Lab Portfolio](https://mitcommlab.mit.edu/meche/commkit/portfolio/) | Select relevant projects and visuals; validates the existing two-project layered case study, not a universal hiring predictor. |
| [MDN localStorage](https://developer.mozilla.org/en-US/docs/Web/API/Window/localStorage) | Browser-local persistence. Clarified scope; storage reset UI optional, not necessary for this cycle. |
| [MDN Clipboard writeText](https://developer.mozilla.org/en-US/docs/Web/API/Clipboard/writeText) | Explicit user-triggered copy; existing browser regression supports the limited disclosure. |
| [OpenRCA upstream](https://github.com/microsoft/OpenRCA) | Full-task benchmark concerns more than component ranking. Clearly distinguish the published OpsBlaze subset; no changed evidence counts. |

Two independent reviewers reproduced an artifact inventory gap using harmless synthetic text files in disposable copies. The original 21 tests passed while one unlisted public file and one stale output remained in the generated publication directory. This is an accidental publication risk, not a detected leak. The coordinator implementation rejects unexpected inputs/outputs and checks an exact file inventory before release. No private data was used in the controls.
