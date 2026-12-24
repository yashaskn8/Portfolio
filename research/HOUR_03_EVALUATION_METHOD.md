# Hour 03 — evidence and evaluation methodology (2026-12-24 UTC)

Nine distinct primary resources were accessed, deduplicated against earlier records. Recommendations below concern method and UI, not certification, hiring success or runtime AI capability.

| Primary source | Date | Finding and implication |
|---|---|---|
| [NeurIPS paper checklist](https://neurips.cc/public/guides/PaperChecklist) | Not established | Specify exact environment and reproducible subset; uncertainty requires justified assumptions. No invented error bars or significance. |
| [scikit-learn common pitfalls](https://scikit-learn.org/stable/common_pitfalls) | Current page, date not established | Test-influenced selection compromises independence; a chronological prefix is not proof of no leakage. |
| [ACM SIGMOD reproducibility](https://reproducibility.sigmodconf.hosting.acm.org/) | Not established | Distinguish artifact availability from independent reproduction, document setup and transformation. Add exact offline report recount, not engine validation. |
| [OpenAI on evals](https://openai.com/index/evals-drive-next-chapter-of-ai/) | 2025-11-19 | Context and success criteria matter; report error frequencies and limitations. |
| [OpenAI evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices) | Not established | Task-specific tests before/after, representative distribution, judgment and metrics. This is transferable discipline, not proof of an agent system. |
| [OpenAI Research Engineer, Codex](https://openai.com/careers/research-engineer-codex-san-francisco/) | Moving page | Role-specific emphasis on hypotheses, failure analysis and evidence. Not an early-career eligibility claim or universal hiring rubric. |
| [W3C WAI table captions](https://www.w3.org/WAI/tutorials/tables/caption-summary/) | 2019-07-27 update | Communicate purpose before dense tables. Keep scope visible outside horizontal scroll. |
| [USWDS table](https://designsystem.digital.gov/components/table/) | Current v3.14.0; date not established | Scrollable tables need usable headers and focusable containers; preserve both. |
| [W3C link purpose](https://www.w3.org/WAI/WCAG22/Understanding/link-purpose-in-context.html) | 2026-10-04 update | Distinguish different destinations with meaningful text. No claim that prior page violated WCAG. |

## New verification, not new engine execution

Exact public candidate report and manifest were retrieved at pinned OpsBlaze source snapshot. SHA-256 of manifest matches report receipt; 43 unique candidate case IDs, 9/22/33 top-1/3/5 counts, 34 first-rank misses and 10 outside top five, MRR 0.4176457748. Candidate rows independently recounted by two workers and the coordinator. Incumbent aggregates are reported; no incumbent per-case rows in artifact. Net improvement +2 reported first-ranked cases (+4.65 pp), not an independently verified paired transition, significance, or generalization result. Same frozen commit's initial Airflow qualification and failed repeat do not establish a code regression. No upstream engine runs or dataset access.

Changes: scoped ranking and integration cards precede table, remove visually misleading bars on unlike denominators, distinct evidence links, offline checksum-bound arithmetic checker, 16 finite public toy UI configurations with literal reference outcomes. No runtime dependency, private evidence or extra external service. Reject universal accuracy, pooling checks/ranks or unsupported sampling intervals.
