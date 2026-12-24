# Hour 04 — mobile information design (2026-12-24 UTC)

Nine distinct primary resources were directly inspected and deduplicated against the 98 previous research records. This is professional design guidance and precedent, not hiring-outcome validation or a claim of WCAG conformance.

| Source | Date | Finding and implementation |
|---|---|---|
| [Julia Evans](https://jvns.ca/) | Homepage undated, dated posts | Direct navigation to projects, talks and writing; preserve the concise engineering entry rather than inventing experience. |
| [Marco Bonzanini](https://marcobonzanini.com/) | Featured work 2021 | Technical examples frame the problem, data and command/output before deeper treatment; retain evidence near the measured result. |
| [W3C understanding reflow](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html) | Updated 2026-10-04 | 320 CSS pixel reflow, exception for genuinely two-dimensional tables; reduce unnecessary scroll, keep controls reflowing. |
| [NN/G visual hierarchy](https://www.nngroup.com/articles/visual-hierarchy-ux-definition/) | 2021-01-17, Kelley Gordon | Scale, contrast and grouping clarify hierarchy; visible counts, smaller readable scope, no color-only distinction. |
| [NN/G progressive disclosure](https://www.nngroup.com/articles/progressive-disclosure/) | 2006-12-03, Jakob Nielsen | Keep essential information upfront and provide clearly labelled routes to depth; don't hide measurement limits. |
| [GOV.UK layout](https://design-system.service.gov.uk/styles/layout/) | Undated | Single column at narrow widths and readable desktop line length; responsive layout by viewport. |
| [W3C Design System tables](https://design-system.w3.org/styles/tables.html) | Undated | Caption, scoped headers and focusable labelled overflow wrapper preserve table understanding. |
| [GOV.UK table](https://design-system.service.gov.uk/components/table/) | Undated | Distinguish row/column headers; simplify data arrangement rather than shrink type. |
| [IBM Carbon data table](https://www.carbondesignsystem.com/building-blocks/core/components/data-table/guidelines) | Worker read 2026-09-30 date | Adequate space and clear headers; avoid clipped text and dependence on tooltips. |

## Applied to observed layout
Prior 320/390 mobile screenshots and independent actual Chromium measurements show horizontal scroll inside both tables (470px content width versus 288/358px available). OpsBlaze evidence column is outside the initial mobile view. Page-level overflow was not observed, and this is not an established WCAG violation. Regroup metric, status and provenance within the same native row header and count/percent together in the result cell. All original measurements, four comparable-only bars, evidence links, filters and limitations remain. A desktop-only inner grid keeps title and scope aligned without duplicating content. The small RepoLens arithmetic table can fit without forced width. Its public worked example replaces an access-restricted repository as primary action, with simulation boundaries visible before the code. Retain accessible native semantics, no new JavaScript/dependencies or external requests.

Rejected: duplicate mobile cards, CSS changing table/header display semantics, hiding scope behind controls, artificial skill or accuracy scores, and generic decoration. No upstream repo modifications.
