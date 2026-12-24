# Hour 05 — interaction reliability (2026-12-24 UTC)

Eight distinct directly inspected primary sources, deduplicated against 107 previous research records.

| Source | Date | Evidence / application |
|---|---|---|
| [Jakob Nielsen, NN/G search](https://www.nngroup.com/articles/search-visible-and-simple/) | 2001-05-12 | Simple visible query interaction matters; short multiword search without advanced syntax. Older studies are not portfolio conversion evidence. |
| [W3C status messages](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html) | Updated 2026-10-04 | Status context and non-disruptive result announcements; clear recovery without moving focus. |
| [W3C APG keyboard interface](https://www.w3.org/WAI/ARIA/apg/practices/keyboard-interface/) | Undated | Native keyboard behavior and predictable focus; use Enter/Space and return focus on clear. |
| [W3C focus order](https://www.w3.org/WAI/WCAG22/Understanding/focus-order.html) | Updated 2026-11-16 | Meaningful focus sequence, avoid extra focus stops; no untested conformance assertion. |
| [GOV.UK progressive enhancement](https://www.gov.uk/service-manual/technology/using-progressive-enhancement) | 2016-05-23, updated 2024-09-27 | Core HTML available when JS unavailable; reveal enhancements only after feature initialization. Government service guidance not a legal claim about personal sites. |
| [MDN Clipboard.writeText](https://developer.mozilla.org/en-US/docs/Web/API/Clipboard/writeText) | Modified 2025-11-30 | Promise and secure-context permission behavior; only report resolved copy, manual-selection fallback on failure. |
| [W3C ARIA22](https://www.w3.org/WAI/WCAG22/Techniques/aria/ARIA22) | Updated 2026-01-12 | Persistent status container before updates; atomic context. No direct assistive technology test claim. |
| [GOV.UK buttons](https://design-system.service.gov.uk/components/button/) | Undated | Action-specific labels and restrained primary CTAs; subordinate Clear search and specific copy actions. |

## Baseline and applied changes
Independent Chromium baseline reproduced stale confirmation on both demo pages after changing displayed content; clipboard still contained earlier snapshot. Reordered words and repeated whitespace returned zero even when both indexed terms existed. Initial search/filter status empty; singular grammar incorrect. No-JS navigation and static data worked, but controls lacked fallback guidance. Source-inferred restored selection gap addressed with startup and pageshow sync, not claimed as universal reproduced bug.

Search uses case-insensitive AND tokens over 14 curated public topics; five additional anchors to real demos/evaluation/benchmark/architecture/reproduction. Explicit search scope, clear button with focus return, and no-match recovery. Copy actions are specific to shown content; changing demo state invalidates confirmation, and late promise resolution cannot resurrect stale status. Clipboard never writes automatically on state change; rejection shows manual-selection fallback. Individual controls revealed after initialization; simulated theme API failure does not disable search. No-JS shows all topic links, metrics and static example with explicit guidance. Keep native controls and all evidence unchanged. Tests include actual Chromium clipboard and controlled local promise rejection/delay; no real permission failure or screen-reader testing claimed.

Rejected broad redesign, fuzzy matching, arbitrary repository search, new JS libraries and automatic clipboard writes. No changes to flagship projects.
