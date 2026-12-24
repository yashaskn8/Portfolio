# Hour 06 — accessibility stress and performance coverage (2026-12-24 UTC)

Seven distinct primary references were directly inspected and deduplicated against earlier research records (the W3C text-spacing page appeared with and without the HTML suffix and is counted once).

| Source | Date | Finding and application |
|---|---|---|
| [W3C text spacing](https://www.w3.org/WAI/WCAG22/Understanding/text-spacing.html) | Updated 2026-11-16 | Simultaneous line-height 1.5, paragraph spacing 2em, letter spacing .12em, word spacing .16em must not cause loss of content. Stress test with these overrides, not default styling requirements. |
| [W3C C36](https://www.w3.org/WAI/WCAG22/Techniques/css/C36) | Updated 2026-01-12 | Allow spacing and wrapping in containers; check for clipping/overlap. Sufficient technique, not sole approach. |
| [W3C focus not obscured minimum](https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum) | Updated 2026-06-15 | Focus must not be entirely hidden by authored content; visible outlines and viewport geometry checked. |
| [W3C Easy Checks](https://www.w3.org/WAI/test-evaluate/preliminary/) | Updated 2023-08-09 | Keyboard, resize, visible labels and focus are useful preliminary checks, not full conformance. CSS font override is not actual browser zoom. |
| [W3C resize text](https://www.w3.org/WAI/WCAG22/Understanding/resize-text.html) | Updated 2026-09-06 | Preserve content and function under enlargement; browser zoom methods differ. |
| [MDN minmax](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Values/minmax) | Modified 2026-11-12 | Zero-minimum flexible grid tracks avoid min-content expansion. |
| [Katie Hempenius, web.dev Lighthouse budgets](https://web.dev/articles/use-lighthouse-for-performance-budgets) | Updated 2019-06-14 | Measure route-specific size/requests and prevent bloat; old thresholds not universal. Lab results differ from field data. |

## Actual baseline and remediation
Independent worker measured one 320px text-spacing page overflow (writing 322px) and 13 root-200%-font page overflows in 36 route/viewport configurations. Examples: 320px writing 477px, RepoLens 375px, OpsBlaze 352px. On OpsBlaze, the 200% root-font table could spill its result cells, while normal and spacing layouts were already contained. Root-font stress is an approximation, not actual browser text zoom or a proven WCAG violation. Forward keyboard spot checks already passed, and inspected palette text token ratios exceeded 5.73:1 in light and 9.11:1 in dark; no claim of exhaustive rendered contrast.

Scoped wrap/grid minimum correction preserves native table and all benchmark evidence, and soft-wraps the small demo code blocks. Test four viewport shapes, nine routes, two text override modes, keyboard and reduced-motion checks. Preserve all earlier browser, axe, copy and no-JavaScript checks. Add a 56 KiB uncompressed local HTML+CSS+JS+favicon route budget; excludes social preview images not loaded by these pages and is not actual network transfer. Extend Lighthouse laboratory coverage to homepage, both projects, evidence, professional profile and writing, with the existing four-category 95 target per route. Qualification is evidence of scoped lab conditions, not field INP, assistive technology testing or full WCAG conformance.

Rejected redesigning adequate palettes, unconditional score promotion, shrinking fonts and hiding overflow. No new runtime dependency or engine execution.
